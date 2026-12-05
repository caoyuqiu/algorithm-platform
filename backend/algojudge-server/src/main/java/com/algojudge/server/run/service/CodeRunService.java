package com.algojudge.server.run.service;

import com.algojudge.common.docker.DockerRunner;
import com.algojudge.common.enums.Language;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.run.dto.RunCodeRequest;
import com.algojudge.server.run.dto.RunResult;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import jakarta.annotation.PostConstruct;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

/**
 * 运行自测：编译 + 用自定义输入跑一次，返回选手程序自己的输出。
 *
 * <p>与判题完全隔离：不读任何测试点、不写提交记录、不参与排名。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class CodeRunService {

    private static final int COMPILE_TIMEOUT_MS = 10_000;
    private static final int MAX_STDOUT_BYTES = 64 * 1024;
    private static final int MAX_STDERR_BYTES = 4 * 1024;
    /** 单次运行允许写出的最大文件，超限会被内核用 SIGXFSZ 杀掉。 */
    private static final long MAX_OUTPUT_FILE_BYTES = 8L * 1024 * 1024;
    private static final int SIGXFSZ_EXIT_CODE = 25;
    private static final int SIGXFSZ_SHELL_EXIT_CODE = 153;
    /** 所有判题/自测容器的统一标签，便于定时回收残留容器。 */
    private static final String DOCKER_LABEL = "algojudge=1";

    private final ProblemMapper problemMapper;
    private final StringRedisTemplate redisTemplate;

    @Value("${algojudge.judge.image:algojudge/runner:24.04}")
    private String image;

    @Value("${algojudge.judge.work-root:../data/work}")
    private String workRoot;

    @Value("${algojudge.judge.run-cooldown-seconds:5}")
    private long runCooldownSeconds;

    @Value("${algojudge.judge.run-concurrency:4}")
    private int runConcurrency;

    /** 全局并发闸门：Docker 启动开销大，同一时刻只允许少量自测在跑。 */
    private Semaphore runSlots;

    @PostConstruct
    void initRunSlots() {
        runSlots = new Semaphore(Math.max(1, runConcurrency), true);
    }

    public RunResult run(Long userId, RunCodeRequest request) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, request.problemNo())
                .eq(Problem::getStatus, "PUBLISHED"));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在或未发布");
        }
        Language language = Language.fromCode(request.language());

        if (!runSlots.tryAcquire()) {
            throw new BizException(ErrorCode.TOO_MANY_REQUESTS, "当前自测人数较多，请稍后再试");
        }
        Path workDir = null;
        try {
            String cooldownKey = "run:cooldown:" + userId;
            Boolean allowed = redisTemplate.opsForValue()
                    .setIfAbsent(cooldownKey, "1", Duration.ofSeconds(runCooldownSeconds));
            if (Boolean.FALSE.equals(allowed)) {
                throw new BizException(ErrorCode.TOO_MANY_REQUESTS,
                        "自测过于频繁，请 " + runCooldownSeconds + " 秒后再试");
            }

            workDir = Path.of(workRoot).toAbsolutePath().normalize()
                    .resolve("run-" + userId + "-" + System.currentTimeMillis());
            Files.createDirectories(workDir);
            Files.writeString(workDir.resolve(language.getSourceFileName()),
                    request.sourceCode(), StandardCharsets.UTF_8);
            Files.writeString(workDir.resolve("in.txt"),
                    request.input() == null ? "" : request.input(), StandardCharsets.UTF_8);

            Run process = runProcess(compileCommand(workDir, problem, language), COMPILE_TIMEOUT_MS);
            if (process.timedOut()) {
                return new RunResult("COMPILE_ERROR", "", "", null, null, "编译超时（10 秒）");
            }
            if (process.exitCode() == 125 || process.exitCode() == 126 || process.exitCode() == 127) {
                return new RunResult("SYSTEM_ERROR", "", "", null, null,
                        "判题容器启动失败：" + truncate(process.output(), 300));
            }
            if (process.exitCode() != 0) {
                return new RunResult("COMPILE_ERROR", "", "", null, null,
                        truncate(process.output(), 8000));
            }

            int limitMs = (int) Math.ceil(problem.getTimeLimitMs()
                    * language.getTimeMultiplier());
            // time 放在 timeout 外层：超时被 KILL 时 time 仍能把耗时/内存写进 time.txt
            String shell = "/usr/bin/time -f '%e %M' -o /work/time.txt timeout -s KILL "
                    + Math.max(1, (int) Math.ceil(limitMs / 1000.0)) + "s "
                    + language.buildRunCommand(language.heapMbFor(problem.getMemoryLimitMb()))
                    + " < /work/in.txt > /work/out.txt 2> /work/err.txt";

            String containerName = "algojudge-run-" + userId + "-" + System.currentTimeMillis();
            DockerRunner.Result run = DockerRunner.run(containerName,
                    runCreateCommand(workDir, problem, shell, containerName), limitMs + 15_000L);
            int[] measured = readMeasurements(workDir.resolve("time.txt"));
            int timeMs = measured[0];
            int memoryKb = measured[1];

            Path outPath = workDir.resolve("out.txt");
            Path errPath = workDir.resolve("err.txt");
            long outSize = sizeOf(outPath);
            String stdout = readLimited(outPath, MAX_STDOUT_BYTES);
            String stderr = readLimited(errPath, MAX_STDERR_BYTES);

            // OOMKilled 是容器给出的权威标记，优先于退出码推断
            if (run.oomKilled()) {
                return new RunResult("MEMORY_LIMIT_EXCEEDED", stdout, stderr, timeMs, memoryKb,
                        "超过内存限制 " + problem.getMemoryLimitMb() + " MB");
            }
            // 兜底：拿不到 OOMKilled 时按 137 + 内存接近上限推断
            int memoryLimitKb = problem.getMemoryLimitMb() * 1024;
            if (run.exitCode() == 137 && memoryKb >= memoryLimitKb * 0.9) {
                return new RunResult("MEMORY_LIMIT_EXCEEDED", stdout, stderr, timeMs, memoryKb,
                        "超过内存限制 " + problem.getMemoryLimitMb() + " MB");
            }
            // timeout 超时的退出码是 124；137 只在耗时确实接近上限时才算超时，
            // 避免用户程序自己 return 137 被误判
            boolean timeoutKilled = run.timedOut() || run.exitCode() == 124
                    || (run.exitCode() == 137 && timeMs >= limitMs * 0.9);
            if (timeoutKilled) {
                return new RunResult("TIME_LIMIT_EXCEEDED", stdout, stderr,
                        Math.max(timeMs, limitMs), memoryKb, "超过时间限制 " + limitMs + " ms");
            }
            if (run.exitCode() == 125 || run.exitCode() == 126 || run.exitCode() == 127) {
                return new RunResult("SYSTEM_ERROR", "", "", timeMs, memoryKb,
                        "判题容器启动失败：" + truncate(run.output(), 300));
            }
            // 只有文件确实写到 fsize 上限才归为输出超限，
            // 避免用户程序恰好 return 25 / 153 被误判
            boolean outputTooLarge = outSize > MAX_OUTPUT_FILE_BYTES
                    || ((run.exitCode() == SIGXFSZ_EXIT_CODE || run.exitCode() == SIGXFSZ_SHELL_EXIT_CODE)
                        && outSize >= MAX_OUTPUT_FILE_BYTES - 64 * 1024);
            if (outputTooLarge) {
                return new RunResult("OUTPUT_LIMIT_EXCEEDED", stdout, stderr, timeMs, memoryKb,
                        "输出文件超过 " + (MAX_OUTPUT_FILE_BYTES / 1024 / 1024) + " MB，进程已被终止");
            }
            if (memoryKb > problem.getMemoryLimitMb() * 1024) {
                return new RunResult("MEMORY_LIMIT_EXCEEDED", stdout, stderr, timeMs, memoryKb,
                        "超过内存限制 " + problem.getMemoryLimitMb() + " MB");
            }
            if (run.exitCode() != 0) {
                return new RunResult("RUNTIME_ERROR", stdout, stderr, timeMs, memoryKb,
                        "程序以退出码 " + run.exitCode() + " 结束");
            }
            if (timeMs > limitMs) {
                return new RunResult("TIME_LIMIT_EXCEEDED", stdout, stderr, timeMs, memoryKb,
                        "超过时间限制 " + limitMs + " ms");
            }
            return new RunResult("SUCCESS", stdout, stderr, timeMs, memoryKb, "运行完成");
        } catch (BizException ex) {
            throw ex;
        } catch (Exception ex) {
            log.error("自测异常 user={}", userId, ex);
            return new RunResult("SYSTEM_ERROR", "", "", null, null, "自测服务异常");
        } finally {
            runSlots.release();
            if (workDir != null) {
                deleteRecursively(workDir);
            }
        }
    }

    private List<String> compileCommand(Path workDir, Problem problem, Language language) {
        List<String> command = dockerBase(workDir, Math.max(1024, problem.getMemoryLimitMb()));
        command.add("sh");
        command.add("-c");
        command.add(language.getCompileCommand());
        return command;
    }

    /** 运行阶段用 create 而不是 run --rm，结束后才能 inspect 到 OOMKilled。 */
    private List<String> runCreateCommand(Path workDir, Problem problem, String shell, String name) {
        List<String> command = new ArrayList<>(List.of("docker", "create", "--name", name));
        command.addAll(dockerFlags(workDir, Math.max(128, problem.getMemoryLimitMb())));
        command.add("sh");
        command.add("-c");
        command.add(shell);
        return command;
    }

    private List<String> dockerBase(Path workDir, int memoryMb) {
        List<String> command = new ArrayList<>(List.of("docker", "run", "--rm"));
        command.addAll(dockerFlags(workDir, memoryMb));
        return command;
    }

    private List<String> dockerFlags(Path workDir, int memoryMb) {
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
        command.add("--ulimit");
        command.add("fsize=" + MAX_OUTPUT_FILE_BYTES);
        command.add("--security-opt");
        command.add("no-new-privileges");
        command.add("--label");
        command.add(DOCKER_LABEL);
        command.add("--label");
        command.add("algojudge.role=run");
        command.add("-v");
        command.add(workDir.toAbsolutePath().normalize().toString().replace('\\', '/') + ":/work");
        command.add("-w");
        command.add("/work");
        command.add(image);
        return command;
    }

    private Run runProcess(List<String> command, long timeoutMs) {
        Process process = null;
        try {
            process = new ProcessBuilder(command).redirectErrorStream(true).start();
            Process finalProcess = process;
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            Thread reader = new Thread(() -> {
                try (InputStream in = finalProcess.getInputStream()) {
                    in.transferTo(output);
                } catch (IOException ignored) {
                    // ignore
                }
            });
            reader.setDaemon(true);
            reader.start();

            boolean finished = process.waitFor(timeoutMs, TimeUnit.MILLISECONDS);
            if (!finished) {
                process.destroyForcibly();
                process.waitFor(2, TimeUnit.SECONDS);
                reader.join(500);
                return new Run(-1, output.toString(StandardCharsets.UTF_8), true);
            }
            reader.join(1000);
            return new Run(process.exitValue(), output.toString(StandardCharsets.UTF_8), false);
        } catch (Exception ex) {
            if (process != null) {
                process.destroyForcibly();
            }
            return new Run(-1, "自测进程启动失败：" + ex.getMessage(), false);
        }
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
            // 解析失败按 0 处理
        }
        return new int[]{0, 0};
    }

    private String readLimited(Path path, int maxBytes) {
        try {
            if (!Files.exists(path)) {
                return "";
            }
            try (InputStream in = Files.newInputStream(path)) {
                byte[] bytes = in.readNBytes(maxBytes + 1);
                boolean truncated = bytes.length > maxBytes;
                int length = Math.min(bytes.length, maxBytes);
                String text = new String(bytes, 0, length, StandardCharsets.UTF_8);
                return truncated ? text + "\n…（输出已截断）" : text;
            }
        } catch (IOException ex) {
            return "";
        }
    }

    private long sizeOf(Path path) {
        try {
            return Files.exists(path) ? Files.size(path) : 0;
        } catch (IOException ex) {
            return 0;
        }
    }

    private String truncate(String text, int max) {
        if (text == null) {
            return null;
        }
        return text.length() <= max ? text : text.substring(0, max);
    }

    /** Windows 上容器刚退出时文件句柄可能还没释放，做几次短重试。 */
    private void deleteRecursively(Path path) {
        if (!Files.exists(path)) {
            return;
        }
        for (int attempt = 1; attempt <= 3; attempt++) {
            try {
                try (Stream<Path> walk = Files.walk(path)) {
                    for (Path item : walk.sorted(Comparator.reverseOrder()).toList()) {
                        Files.deleteIfExists(item);
                    }
                }
                return;
            } catch (IOException ex) {
                if (attempt == 3) {
                    log.warn("自测工作目录清理失败 path={} error={}", path, ex.getMessage());
                    return;
                }
                try {
                    Thread.sleep(300L * attempt);
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    return;
                }
            }
        }
    }

    private record Run(int exitCode, String output, boolean timedOut) {
    }
}
