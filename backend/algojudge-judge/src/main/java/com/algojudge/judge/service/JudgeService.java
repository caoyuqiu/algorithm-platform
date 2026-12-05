package com.algojudge.judge.service;

import com.algojudge.common.docker.DockerRunner;
import com.algojudge.common.enums.Language;
import com.algojudge.judge.checker.CheckResult;
import com.algojudge.judge.checker.Checkers;
import com.algojudge.judge.checker.OutputChecker;
import com.algojudge.judge.config.JudgeProperties;
import com.algojudge.judge.entity.Problem;
import com.algojudge.judge.entity.ProblemTestcase;
import com.algojudge.judge.entity.Submission;
import com.algojudge.judge.entity.SubmissionCaseResult;
import com.algojudge.judge.mapper.ProblemMapper;
import com.algojudge.judge.mapper.ProblemTestcaseMapper;
import com.algojudge.judge.mapper.SubmissionCaseResultMapper;
import com.algojudge.judge.mapper.SubmissionMapper;
import com.algojudge.judge.mapper.UserProgressMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

/**
 * 判题主流程：编译一次 → 逐点运行 → 逐点比较 → 按赛制汇总。
 *
 * <p>判定规则见 docs/05-判题机设计.md：
 * 运行层只负责超时、内存、退出码；比较层由题目的 checker_type 决定；
 * 汇总层按 scoring_mode 选择 ACM（遇错即停）或 OI（全跑、按点计分）。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class JudgeService {

    private static final Set<String> QUEUED_STATES = Set.of("PENDING", "QUEUED");
    private static final int COMPILE_TIMEOUT_MS = 10_000;
    private static final int DEFAULT_TESTCASE_SCORE = 10;
    private static final int MAX_TEXT_BYTES = 2 * 1024 * 1024;

    private static final String ACCEPTED = "ACCEPTED";
    private static final String PARTIAL = "PARTIAL";
    private static final String SKIPPED = "SKIPPED";
    private static final String WRONG_ANSWER = "WRONG_ANSWER";
    private static final String TIME_LIMIT_EXCEEDED = "TIME_LIMIT_EXCEEDED";
    private static final String MEMORY_LIMIT_EXCEEDED = "MEMORY_LIMIT_EXCEEDED";
    private static final String RUNTIME_ERROR = "RUNTIME_ERROR";
    private static final String OUTPUT_LIMIT_EXCEEDED = "OUTPUT_LIMIT_EXCEEDED";
    private static final String COMPILE_ERROR = "COMPILE_ERROR";
    private static final String SYSTEM_ERROR = "SYSTEM_ERROR";

    private final SubmissionMapper submissionMapper;
    private final ProblemMapper problemMapper;
    private final ProblemTestcaseMapper testcaseMapper;
    private final SubmissionCaseResultMapper caseResultMapper;
    private final UserProgressMapper userProgressMapper;
    private final JudgeProperties properties;

    public void judge(Long submissionId) {
        Submission submission = submissionMapper.selectById(submissionId);
        if (submission == null || !QUEUED_STATES.contains(submission.getStatus())) {
            return;
        }
        if (submissionMapper.markJudging(submissionId, properties.getConsumerName()) == 0) {
            return;
        }

        Path workDir = null;
        try {
            Problem problem = problemMapper.selectById(submission.getProblemId());
            if (problem == null) {
                markSystemError(submissionId, "题目不存在");
                return;
            }
            List<ProblemTestcase> testcases = loadTestcases(problem.getId());
            if (testcases.isEmpty()) {
                markSystemError(submissionId, "题目没有配置测试点");
                return;
            }

            Language language;
            OutputChecker checker;
            try {
                language = Language.fromCode(submission.getLanguage());
                checker = Checkers.of(problem.getCheckerType());
            } catch (IllegalArgumentException ex) {
                markSystemError(submissionId, ex.getMessage());
                return;
            }

            Path testcaseRootPath = Path.of(properties.getTestcaseRoot()).toAbsolutePath().normalize();
            workDir = Path.of(properties.getWorkRoot()).toAbsolutePath().normalize()
                    .resolve("submission-" + submissionId);
            deleteRecursively(workDir);
            Files.createDirectories(workDir);
            Files.writeString(workDir.resolve(language.getSourceFileName()),
                    submission.getSourceCode(), StandardCharsets.UTF_8);

            RunResult compile = runProcess(compileCommand(workDir, problem, language), COMPILE_TIMEOUT_MS);
            if (compile.timedOut()) {
                finishCompileError(submissionId, "编译超时（10 秒）");
                return;
            }
            if (compile.exitCode() == 125 || compile.exitCode() == 126 || compile.exitCode() == 127) {
                markSystemError(submissionId, "判题容器启动失败：" + truncate(compile.output(), 300));
                return;
            }
            if (compile.exitCode() != 0) {
                finishCompileError(submissionId, truncate(compile.output(), 20_000));
                return;
            }

            double eps = problem.getFloatEps() == null ? 1e-6 : problem.getFloatEps().doubleValue();
            JudgeOutcome outcome = runAllCases(problem, language, checker, eps,
                    testcases, workDir, testcaseRootPath);

            persistOutcome(submission, problem, outcome);
            updateUserProgress(submission, outcome.status(), outcome.score(),
                    outcome.maxTimeMs(), outcome.maxMemoryKb());

            log.info("判题完成 submission={} language={} status={} score={} tests={} maxTime={}ms maxMemory={}KB",
                    submissionId, language.getCode(), outcome.status(), outcome.score(),
                    outcome.cases().size(), outcome.maxTimeMs(), outcome.maxMemoryKb());
        } catch (Exception ex) {
            log.error("判题异常 submission={}", submissionId, ex);
            markSystemError(submissionId, "判题异常：" + ex.getMessage());
        } finally {
            if (workDir != null) {
                try {
                    deleteRecursively(workDir);
                } catch (IOException ignored) {
                    // 临时目录清理失败不影响判题结果
                }
            }
        }
    }

    private List<ProblemTestcase> loadTestcases(Long problemId) {
        return testcaseMapper.selectList(new LambdaQueryWrapper<ProblemTestcase>()
                .eq(ProblemTestcase::getProblemId, problemId)
                .orderByAsc(ProblemTestcase::getSortOrder)
                .orderByAsc(ProblemTestcase::getId));
    }

    private JudgeOutcome runAllCases(Problem problem, Language language,
                                     OutputChecker checker, double eps, List<ProblemTestcase> testcases,
                                     Path workDir, Path testcaseRootPath) {
        boolean oi = "OI".equalsIgnoreCase(problem.getScoringMode());
        List<CaseOutcome> cases = new ArrayList<>(testcases.size());
        int maxTime = 0;
        int maxMemory = 0;
        int totalScore = 0;
        String firstFailure = null;

        for (int i = 0; i < testcases.size(); i++) {
            ProblemTestcase testcase = testcases.get(i);
            int caseNo = i + 1;

            if (firstFailure != null && !oi) {
                cases.add(CaseOutcome.skipped(caseNo, testcase.getId()));
                continue;
            }

            CaseOutcome outcome = runCase(problem, language, testcase, caseNo,
                    workDir, testcaseRootPath, checker, eps);
            cases.add(outcome);
            maxTime = Math.max(maxTime, outcome.timeMs());
            maxMemory = Math.max(maxMemory, outcome.memoryKb());
            if (outcome.accepted()) {
                totalScore += outcome.score();
            } else if (firstFailure == null) {
                firstFailure = outcome.status();
            }
        }

        String status;
        int score;
        if (!oi) {
            status = firstFailure == null ? ACCEPTED : firstFailure;
            score = firstFailure == null ? 100 : 0;
        } else if (firstFailure == null) {
            status = ACCEPTED;
            score = totalScore;
        } else if (totalScore > 0) {
            status = PARTIAL;
            score = totalScore;
        } else {
            status = firstFailure;
            score = 0;
        }
        return new JudgeOutcome(status, score, maxTime, maxMemory, cases);
    }

    private CaseOutcome runCase(Problem problem, Language language,
                                ProblemTestcase testcase, int caseNo, Path workDir,
                                Path testcaseRootPath, OutputChecker checker, double eps) {
        Path input = testcaseRootPath.resolve(testcase.getInputPath());
        Path expected = testcaseRootPath.resolve(testcase.getOutputPath());
        if (!Files.exists(input) || !Files.exists(expected)) {
            return CaseOutcome.failure(caseNo, testcase.getId(), SYSTEM_ERROR, 0, 0, "测试点文件缺失");
        }

        int limitMs = effectiveLimitMs(problem, language);
        long expectedBytes;
        try {
            expectedBytes = Files.size(expected);
        } catch (IOException ex) {
            return CaseOutcome.failure(caseNo, testcase.getId(), SYSTEM_ERROR, 0, 0, "测试点文件读取失败");
        }
        long outputLimitBytes = Math.max(properties.getMaxOutputBytes(), expectedBytes * 2);

        // time 放在 timeout 外层：超时被 KILL 时 time 仍能把耗时/内存写进 time.txt
        String shell = "/usr/bin/time -f '%e %M' -o /work/time.txt timeout -s KILL "
                + timeoutSeconds(limitMs)
                + "s " + language.buildRunCommand(language.heapMbFor(problem.getMemoryLimitMb()))
                + " < /case/" + testcase.getInputPath()
                + " > /work/out.txt 2> /work/err.txt";

        String containerName = "algojudge-case-" + System.nanoTime();
        DockerRunner.Result run = DockerRunner.run(containerName,
                runCreateCommand(workDir, problem, testcaseRootPath, shell, containerName),
                limitMs + 15_000L);

        int[] measured = readMeasurements(workDir.resolve("time.txt"));
        int timeMs = measured[0];
        int memoryKb = measured[1];

        try {
            // OOMKilled 是容器给出的权威标记，优先于退出码推断
            if (run.oomKilled()) {
                return CaseOutcome.failure(caseNo, testcase.getId(), MEMORY_LIMIT_EXCEEDED,
                        timeMs, memoryKb, "超过内存限制");
            }
            // 兜底：拿不到 OOMKilled 时按 137 + 内存接近上限推断
            int memoryLimitKb = problem.getMemoryLimitMb() * 1024;
            if (run.exitCode() == 137 && memoryKb >= memoryLimitKb * 0.9) {
                return CaseOutcome.failure(caseNo, testcase.getId(), MEMORY_LIMIT_EXCEEDED,
                        timeMs, memoryKb, "超过内存限制");
            }
            // timeout 超时的退出码是 124；137 只在耗时确实接近上限时才算超时，
            // 避免用户程序自己 return 137 被误判
            boolean timeoutKilled = run.timedOut() || run.exitCode() == 124
                    || (run.exitCode() == 137 && timeMs >= limitMs * 0.9);
            if (timeoutKilled) {
                return CaseOutcome.failure(caseNo, testcase.getId(), TIME_LIMIT_EXCEEDED,
                        Math.max(timeMs, limitMs), memoryKb, "超过时间限制");
            }
            if (run.exitCode() == 125 || run.exitCode() == 126 || run.exitCode() == 127) {
                return CaseOutcome.failure(caseNo, testcase.getId(), SYSTEM_ERROR, timeMs, memoryKb,
                        "判题容器启动失败：" + truncate(run.output(), 300));
            }

            long outputSize = sizeOf(workDir.resolve("out.txt"));
            long errorSize = sizeOf(workDir.resolve("err.txt"));
            if (outputSize > outputLimitBytes || errorSize > outputLimitBytes) {
                return CaseOutcome.failure(caseNo, testcase.getId(), OUTPUT_LIMIT_EXCEEDED,
                        timeMs, memoryKb, "输出超过限制");
            }
            if (memoryKb > problem.getMemoryLimitMb() * 1024) {
                return CaseOutcome.failure(caseNo, testcase.getId(), MEMORY_LIMIT_EXCEEDED,
                        timeMs, memoryKb, "超过内存限制");
            }
            if (run.exitCode() != 0) {
                return CaseOutcome.failure(caseNo, testcase.getId(), RUNTIME_ERROR,
                        timeMs, memoryKb, "退出码 " + run.exitCode());
            }
            if (timeMs > limitMs) {
                return CaseOutcome.failure(caseNo, testcase.getId(), TIME_LIMIT_EXCEEDED,
                        timeMs, memoryKb, "超过时间限制");
            }

            String actual = readText(workDir.resolve("out.txt"));
            String expectedText = readText(expected);
            CheckResult result = checker.check(expectedText, actual, eps);
            if (!result.accepted()) {
                return CaseOutcome.failure(caseNo, testcase.getId(), WRONG_ANSWER,
                        timeMs, memoryKb, result.message());
            }
            return CaseOutcome.success(caseNo, testcase.getId(), timeMs, memoryKb, scoreOf(testcase));
        } catch (IOException ex) {
            return CaseOutcome.failure(caseNo, testcase.getId(), SYSTEM_ERROR, timeMs, memoryKb, "读取输出失败");
        } finally {
            try {
                Files.deleteIfExists(workDir.resolve("out.txt"));
                Files.deleteIfExists(workDir.resolve("err.txt"));
                Files.deleteIfExists(workDir.resolve("time.txt"));
            } catch (IOException ignored) {
                // ignore
            }
        }
    }

    private void persistOutcome(Submission submission, Problem problem, JudgeOutcome outcome) {
        LambdaQueryWrapper<SubmissionCaseResult> existing = new LambdaQueryWrapper<SubmissionCaseResult>()
                .eq(SubmissionCaseResult::getSubmissionId, submission.getId());
        caseResultMapper.delete(existing);

        for (CaseOutcome item : outcome.cases()) {
            SubmissionCaseResult row = new SubmissionCaseResult();
            row.setSubmissionId(submission.getId());
            row.setTestcaseId(item.testcaseId());
            row.setCaseNo(item.caseNo());
            row.setStatus(item.status());
            row.setScore(item.score());
            row.setTimeUsedMs(item.timeMs());
            row.setMemoryUsedKb(item.memoryKb());
            row.setMessage(truncate(item.message(), 500));
            caseResultMapper.insert(row);
        }

        Submission update = new Submission();
        update.setId(submission.getId());
        update.setStatus(outcome.status());
        update.setScore(outcome.score());
        update.setTimeUsedMs(outcome.maxTimeMs());
        update.setMemoryUsedKb(outcome.maxMemoryKb());
        update.setJudgedAt(LocalDateTime.now(ZoneOffset.UTC));
        if (SYSTEM_ERROR.equals(outcome.status())) {
            update.setErrorMessage("判题机异常，可重新提交或等待重测");
        }
        submissionMapper.updateById(update);
    }

    private void updateUserProgress(Submission submission, String status, int score, int timeMs, int memoryKb) {
        boolean accepted = ACCEPTED.equals(status);
        // rejudge 幂等：submission 是判题前 selectById 读到的，acceptedCounted 记录了
        // 该提交之前是否已计入 accepted_count。按「本次是否 AC - 上次是否已计入」的差值
        // 调整，使同一条提交无论被 rejudge 多少次都不会重复计数。
        int previouslyCounted = (submission.getAcceptedCounted() != null
                && submission.getAcceptedCounted() == 1) ? 1 : 0;
        int shouldCount = accepted ? 1 : 0;
        int acceptedDelta = shouldCount - previouslyCounted;

        try {
            if (accepted || score > 0) {
                String existing = userProgressMapper.selectStatus(submission.getUserId(), submission.getProblemId());
                boolean firstSolved = accepted && !"SOLVED".equals(existing);
                String newStatus = accepted || "SOLVED".equals(existing) ? "SOLVED" : "ATTEMPTED";
                userProgressMapper.upsert(submission.getUserId(), submission.getProblemId(), newStatus,
                        accepted ? LocalDateTime.now(ZoneOffset.UTC) : null,
                        timeMs > 0 ? timeMs : null,
                        memoryKb > 0 ? memoryKb : null,
                        score);
                if (firstSolved) {
                    userProgressMapper.incrementSolved(submission.getUserId());
                }
            }
            // delta=0（状态未变）时不触碰计数器，天然幂等；AC <-> 非 AC 翻转时正确 ±1。
            if (acceptedDelta != 0) {
                userProgressMapper.adjustAcceptedCount(submission.getUserId(), acceptedDelta);
                userProgressMapper.markAcceptedCounted(submission.getId(), shouldCount);
            }
        } catch (Exception ex) {
            log.warn("更新用户进度失败 submission={}", submission.getId(), ex);
        }
    }

    private int effectiveLimitMs(Problem problem, Language language) {
        double multiplier = properties.multiplierFor(language);
        return (int) Math.ceil(problem.getTimeLimitMs() * multiplier);
    }

    private int timeoutSeconds(int limitMs) {
        return Math.max(1, (int) Math.ceil(limitMs / 1000.0));
    }

    private int scoreOf(ProblemTestcase testcase) {
        return testcase.getScore() == null || testcase.getScore() <= 0
                ? DEFAULT_TESTCASE_SCORE : testcase.getScore();
    }

    private int[] readMeasurements(Path timeFile) {
        try {
            if (!Files.exists(timeFile)) {
                return new int[]{0, 0};
            }
            // 程序被信号杀死时，time.txt 首行会是 "Command terminated by signal N"，
            // 真正的数据在最后一行，因此从后往前找可解析的行
            String[] lines = Files.readString(timeFile, StandardCharsets.UTF_8).trim().split("\\R");
            for (int i = lines.length - 1; i >= 0; i--) {
                String[] parts = lines[i].trim().split("\\s+");
                if (parts.length < 2) {
                    continue;
                }
                try {
                    return new int[]{(int) Math.round(Double.parseDouble(parts[0]) * 1000),
                            Integer.parseInt(parts[1])};
                } catch (NumberFormatException ignored) {
                    // 继续尝试上一行
                }
            }
        } catch (Exception ignored) {
            // 时间文件解析失败时按 0 处理，由退出码与超时兜底
        }
        return new int[]{0, 0};
    }

    private long sizeOf(Path path) {
        try {
            return Files.exists(path) ? Files.size(path) : 0;
        } catch (IOException ex) {
            return 0;
        }
    }

    private String readText(Path path) throws IOException {
        byte[] bytes = Files.readAllBytes(path);
        int length = Math.min(bytes.length, MAX_TEXT_BYTES);
        return new String(bytes, 0, length, StandardCharsets.UTF_8);
    }

    private List<String> compileCommand(Path workDir, Problem problem, Language language) {
        // 编译器自身比运行期更吃内存，编译阶段单独放宽
        List<String> command = dockerBase(workDir, Math.max(1024, problem.getMemoryLimitMb()), null);
        command.add("sh");
        command.add("-c");
        command.add(language.getCompileCommand());
        return command;
    }

    /** 运行阶段用 create 而不是 run --rm，结束后才能 inspect 到 OOMKilled。 */
    private List<String> runCreateCommand(Path workDir, Problem problem, Path testcaseRootPath,
                                          String shell, String name) {
        List<String> command = new ArrayList<>(List.of("docker", "create", "--name", name));
        command.addAll(dockerFlags(workDir, Math.max(128, problem.getMemoryLimitMb()), testcaseRootPath));
        command.add("sh");
        command.add("-c");
        command.add(shell);
        return command;
    }

    private List<String> dockerBase(Path workDir, int memoryMb, Path testcaseRootPath) {
        List<String> command = new ArrayList<>(List.of("docker", "run", "--rm"));
        command.addAll(dockerFlags(workDir, memoryMb, testcaseRootPath));
        return command;
    }

    private List<String> dockerFlags(Path workDir, int memoryMb, Path testcaseRootPath) {
        List<String> command = new ArrayList<>();
        command.add("--network");
        command.add("none");
        command.add("--cpus");
        command.add("1");
        command.add("--memory");
        command.add(memoryMb + "m");
        command.add("--memory-swap");
        command.add(memoryMb + "m");
        command.add("--pids-limit");
        command.add("64");
        command.add("--read-only");
        command.add("--tmpfs");
        command.add("/tmp:rw,size=64m");
        command.add("--ulimit");
        command.add("nofile=64");
        command.add("--security-opt");
        command.add("no-new-privileges");
        command.add("--label");
        command.add("algojudge=1");
        command.add("--label");
        command.add("algojudge.role=judge");
        command.add("-v");
        command.add(toDockerPath(workDir) + ":/work");
        command.add("-w");
        command.add("/work");
        if (testcaseRootPath != null) {
            command.add("-v");
            command.add(toDockerPath(testcaseRootPath) + ":/case:ro");
        }
        command.add(properties.getImage());
        return command;
    }

    private String toDockerPath(Path path) {
        return path.toAbsolutePath().normalize().toString().replace('\\', '/');
    }

    private RunResult runProcess(List<String> command, long timeoutMs) {
        Process process = null;
        try {
            ProcessBuilder builder = new ProcessBuilder(command).redirectErrorStream(true);
            process = builder.start();
            Process finalProcess = process;
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            Thread reader = new Thread(() -> {
                try (InputStream in = finalProcess.getInputStream()) {
                    in.transferTo(output);
                } catch (IOException ignored) {
                    // 进程结束时的读取异常不影响结果
                }
            });
            reader.setDaemon(true);
            reader.start();

            boolean finished = process.waitFor(timeoutMs, TimeUnit.MILLISECONDS);
            if (!finished) {
                process.destroyForcibly();
                process.waitFor(2, TimeUnit.SECONDS);
                reader.join(500);
                return new RunResult(-1, output.toString(StandardCharsets.UTF_8), true);
            }
            reader.join(1000);
            return new RunResult(process.exitValue(), output.toString(StandardCharsets.UTF_8), false);
        } catch (Exception ex) {
            if (process != null) {
                process.destroyForcibly();
            }
            return new RunResult(-1, "判题进程启动失败：" + ex.getMessage(), false);
        }
    }

    private void finishCompileError(Long submissionId, String message) {
        Submission update = new Submission();
        update.setId(submissionId);
        update.setStatus(COMPILE_ERROR);
        update.setScore(0);
        update.setCompileMessage(message == null || message.isBlank() ? "编译失败" : message);
        update.setJudgedAt(LocalDateTime.now(ZoneOffset.UTC));
        submissionMapper.updateById(update);
    }

    private void markSystemError(Long submissionId, String message) {
        Submission update = new Submission();
        update.setId(submissionId);
        update.setStatus(SYSTEM_ERROR);
        update.setErrorMessage(truncate(message, 2000));
        update.setJudgedAt(LocalDateTime.now(ZoneOffset.UTC));
        submissionMapper.updateById(update);
    }

    private String truncate(String text, int max) {
        if (text == null) {
            return null;
        }
        return text.length() <= max ? text : text.substring(0, max);
    }

    /** Windows 上容器刚退出时文件句柄可能还没释放，做几次短重试。 */
    private void deleteRecursively(Path path) throws IOException {
        if (!Files.exists(path)) {
            return;
        }
        IOException lastError = null;
        for (int attempt = 1; attempt <= 3; attempt++) {
            try (Stream<Path> walk = Files.walk(path)) {
                for (Path item : walk.sorted(Comparator.reverseOrder()).toList()) {
                    Files.deleteIfExists(item);
                }
                return;
            } catch (IOException ex) {
                lastError = ex;
                try {
                    Thread.sleep(300L * attempt);
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        }
        log.warn("判题工作目录清理失败 path={} error={}", path,
                lastError == null ? "unknown" : lastError.getMessage());
        if (lastError != null) {
            throw lastError;
        }
    }

    private record RunResult(int exitCode, String output, boolean timedOut) {
    }

    private record CaseOutcome(int caseNo, Long testcaseId, String status, int timeMs,
                               int memoryKb, int score, String message) {

        static CaseOutcome success(int caseNo, Long testcaseId, int timeMs, int memoryKb, int score) {
            return new CaseOutcome(caseNo, testcaseId, ACCEPTED, timeMs, memoryKb, score, null);
        }

        static CaseOutcome failure(int caseNo, Long testcaseId, String status, int timeMs,
                                   int memoryKb, String message) {
            return new CaseOutcome(caseNo, testcaseId, status, timeMs, memoryKb, 0, message);
        }

        static CaseOutcome skipped(int caseNo, Long testcaseId) {
            return new CaseOutcome(caseNo, testcaseId, SKIPPED, 0, 0, 0, null);
        }

        boolean accepted() {
            return ACCEPTED.equals(status);
        }
    }

    private record JudgeOutcome(String status, int score, int maxTimeMs, int maxMemoryKb,
                                List<CaseOutcome> cases) {
    }
}
