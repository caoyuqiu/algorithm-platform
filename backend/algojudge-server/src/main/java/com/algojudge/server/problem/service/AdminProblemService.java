package com.algojudge.server.problem.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.enums.Language;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.problem.dto.AdminProblemDetail;
import com.algojudge.server.problem.dto.AdminProblemSummary;
import com.algojudge.server.problem.dto.AdminProblemUpsertRequest;
import com.algojudge.server.problem.dto.AdminTestcaseItem;
import com.algojudge.server.problem.dto.SampleItem;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.entity.ProblemCodeTemplate;
import com.algojudge.server.problem.entity.ProblemSample;
import com.algojudge.server.problem.entity.ProblemTagRow;
import com.algojudge.server.problem.entity.ProblemTestcase;
import com.algojudge.server.problem.entity.Tag;
import com.algojudge.server.problem.mapper.ProblemCodeTemplateMapper;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.problem.mapper.ProblemSampleMapper;
import com.algojudge.server.problem.mapper.ProblemTagMapper;
import com.algojudge.server.problem.mapper.ProblemTestcaseMapper;
import com.algojudge.server.problem.mapper.TagMapper;
import com.algojudge.server.submission.entity.Submission;
import com.algojudge.server.submission.mapper.SubmissionMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Stream;

/** 管理端题库：建题、编辑、发布/下架、删除与测试用例上传。 */
@Service
@RequiredArgsConstructor
public class AdminProblemService {

    private static final Set<String> DIFFICULTIES = Set.of("EASY", "MEDIUM", "HARD");
    private static final Set<String> STATUSES = Set.of("DRAFT", "PUBLISHED", "ARCHIVED");

    private final ProblemMapper problemMapper;
    private final ProblemSampleMapper sampleMapper;
    private final ProblemCodeTemplateMapper templateMapper;
    private final ProblemTestcaseMapper testcaseMapper;
    private final TagMapper tagMapper;
    private final ProblemTagMapper problemTagMapper;
    private final SubmissionMapper submissionMapper;

    @Value("${algojudge.storage.testcase-root:../data/testcases}")
    private String testcaseRoot;

    public PageResult<AdminProblemSummary> list(int page, int size, String keyword,
                                                String difficulty, String status) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(100, Math.max(1, size));
        if (StringUtils.hasText(difficulty) && !DIFFICULTIES.contains(difficulty)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "难度参数不正确");
        }
        if (StringUtils.hasText(status) && !STATUSES.contains(status)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "状态参数不正确");
        }

        LambdaQueryWrapper<Problem> wrapper = new LambdaQueryWrapper<Problem>()
                .like(StringUtils.hasText(keyword), Problem::getTitle, keyword == null ? null : keyword.trim())
                .eq(StringUtils.hasText(difficulty), Problem::getDifficulty, difficulty)
                .eq(StringUtils.hasText(status), Problem::getStatus, status)
                .orderByDesc(Problem::getId);

        Page<Problem> result = problemMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<Long> ids = result.getRecords().stream().map(Problem::getId).toList();
        Map<Long, List<String>> tags = loadTags(ids);
        Map<Long, Long> testcaseCounts = loadTestcaseCounts(ids);

        List<AdminProblemSummary> items = result.getRecords().stream()
                .map(problem -> new AdminProblemSummary(
                        problem.getId(),
                        problem.getProblemNo(),
                        problem.getTitle(),
                        problem.getDifficulty(),
                        problem.getCategory(),
                        problem.getSubcategory(),
                        problem.getStatus(),
                        tags.getOrDefault(problem.getId(), List.of()),
                        testcaseCounts.getOrDefault(problem.getId(), 0L),
                        problem.getTimeLimitMs(),
                        problem.getMemoryLimitMb(),
                        problem.getUpdatedAt()))
                .toList();
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    public AdminProblemDetail detail(Long id) {
        return toDetail(requireProblem(id));
    }

    @Transactional
    public AdminProblemDetail create(Long userId, AdminProblemUpsertRequest request) {
        validate(request);
        int problemNo = request.problemNo() == null
                ? problemMapper.selectMaxProblemNo() + 1
                : request.problemNo();
        if (problemMapper.selectCount(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo)) > 0) {
            throw new BizException(ErrorCode.CONFLICT, "题号 " + problemNo + " 已存在");
        }

        Problem problem = new Problem();
        problem.setProblemNo(problemNo);
        applyFields(problem, request);
        problem.setStatus(normalizeStatus(request.status()));
        problem.setCreatedBy(userId);
        try {
            problemMapper.insert(problem);
        } catch (DuplicateKeyException ex) {
            throw new BizException(ErrorCode.CONFLICT, "题号 " + problemNo + " 已存在，请重试");
        }

        replaceSamples(problem.getId(), request.samples());
        replaceTemplates(problem.getId(), request.templates());
        replaceTags(problem.getId(), request.tags());
        return toDetail(problem);
    }

    @Transactional
    public AdminProblemDetail update(Long id, AdminProblemUpsertRequest request) {
        validate(request);
        Problem problem = requireProblem(id);

        if (request.problemNo() != null && !request.problemNo().equals(problem.getProblemNo())) {
            if (request.problemNo() <= 0) {
                throw new BizException(ErrorCode.BAD_REQUEST, "题号必须是正整数");
            }
            if (problemMapper.selectCount(new LambdaQueryWrapper<Problem>()
                    .eq(Problem::getProblemNo, request.problemNo())) > 0) {
                throw new BizException(ErrorCode.CONFLICT, "题号 " + request.problemNo() + " 已存在");
            }
            problem.setProblemNo(request.problemNo());
        }

        applyFields(problem, request);
        if (StringUtils.hasText(request.status())) {
            problem.setStatus(normalizeStatus(request.status()));
        }
        problemMapper.updateById(problem);

        replaceSamples(id, request.samples());
        replaceTemplates(id, request.templates());
        replaceTags(id, request.tags());
        return toDetail(problem);
    }

    public void publish(Long id, boolean published) {
        Problem problem = requireProblem(id);
        problem.setStatus(published ? "PUBLISHED" : "DRAFT");
        problemMapper.updateById(problem);
    }

    @Transactional
    public void delete(Long id) {
        Problem problem = requireProblem(id);
        long submissions = submissionMapper.selectCount(new LambdaQueryWrapper<Submission>()
                .eq(Submission::getProblemId, id));
        if (submissions > 0) {
            throw new BizException(ErrorCode.BAD_REQUEST, "该题已有提交记录，不能删除；可以改为下架");
        }
        sampleMapper.delete(new LambdaQueryWrapper<ProblemSample>().eq(ProblemSample::getProblemId, id));
        templateMapper.delete(new LambdaQueryWrapper<ProblemCodeTemplate>().eq(ProblemCodeTemplate::getProblemId, id));
        problemTagMapper.deleteByProblemId(id);
        testcaseMapper.delete(new LambdaQueryWrapper<ProblemTestcase>().eq(ProblemTestcase::getProblemId, id));
        deleteRecursively(testcaseDir(id));
        problemMapper.deleteById(problem.getId());
    }

    public List<AdminTestcaseItem> testcases(Long problemId) {
        requireProblem(problemId);
        return testcaseMapper.selectList(new LambdaQueryWrapper<ProblemTestcase>()
                        .eq(ProblemTestcase::getProblemId, problemId)
                        .orderByAsc(ProblemTestcase::getSortOrder))
                .stream()
                .map(this::toTestcaseItem)
                .toList();
    }

    @Transactional
    public AdminTestcaseItem uploadTestcase(Long problemId, MultipartFile input,
                                            MultipartFile output, int score) {
        requireProblem(problemId);
        if (input == null || input.isEmpty()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "请选择输入文件（.in）");
        }
        if (output == null || output.isEmpty()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "请选择输出文件（.out）");
        }
        int safeScore = Math.min(1000, Math.max(0, score));

        String token = UUID.randomUUID().toString().replace("-", "");
        String inputName = "in_" + token + ".txt";
        String outputName = "out_" + token + ".txt";
        Path dir = testcaseDir(problemId);
        Path targetInput = dir.resolve(inputName);
        Path targetOutput = dir.resolve(outputName);
        try {
            Files.createDirectories(dir);
            input.transferTo(targetInput);
            output.transferTo(targetOutput);
        } catch (IOException ex) {
            throw new BizException(ErrorCode.INTERNAL_ERROR, "测试用例保存失败");
        }

        ProblemTestcase testcase = new ProblemTestcase();
        testcase.setProblemId(problemId);
        testcase.setInputPath(problemId + "/" + inputName);
        testcase.setOutputPath(problemId + "/" + outputName);
        testcase.setInputSize((int) Math.min(sizeOf(targetInput), Integer.MAX_VALUE));
        testcase.setOutputSize((int) Math.min(sizeOf(targetOutput), Integer.MAX_VALUE));
        testcase.setScore(safeScore);
        testcase.setSortOrder(nextSortOrder(problemId));
        testcaseMapper.insert(testcase);
        return toTestcaseItem(testcase);
    }

    public void deleteTestcase(Long problemId, Long testcaseId) {
        ProblemTestcase testcase = testcaseMapper.selectById(testcaseId);
        if (testcase == null || !problemId.equals(testcase.getProblemId())) {
            throw new BizException(ErrorCode.NOT_FOUND, "测试点不存在");
        }
        testcaseMapper.deleteById(testcaseId);
        Path root = Path.of(testcaseRoot).toAbsolutePath().normalize();
        deleteFile(root, testcase.getInputPath());
        deleteFile(root, testcase.getOutputPath());
    }

    /* ---------------- 内部实现 ---------------- */

    private Problem requireProblem(Long id) {
        Problem problem = id == null ? null : problemMapper.selectById(id);
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在");
        }
        return problem;
    }

    private void applyFields(Problem problem, AdminProblemUpsertRequest request) {
        problem.setTitle(request.title().trim());
        problem.setDifficulty(request.difficulty().trim().toUpperCase());
        problem.setCategory(trimToNull(request.category()));
        problem.setSubcategory(trimToNull(request.subcategory()));
        problem.setDescription(request.description().trim());
        problem.setInputFormat(trimToNull(request.inputFormat()));
        problem.setOutputFormat(trimToNull(request.outputFormat()));
        problem.setConstraints(trimToNull(request.constraints()));
        problem.setExpectedComplexity(trimToNull(request.expectedComplexity()));
        problem.setTimeLimitMs(request.timeLimitMs() == null
                ? (problem.getTimeLimitMs() == null ? 1000 : problem.getTimeLimitMs())
                : request.timeLimitMs());
        problem.setMemoryLimitMb(request.memoryLimitMb() == null
                ? (problem.getMemoryLimitMb() == null ? 256 : problem.getMemoryLimitMb())
                : request.memoryLimitMb());
        problem.setSource(trimToNull(request.source()));
        problem.setSourceUrl(trimToNull(request.sourceUrl()));
        problem.setLicense(trimToNull(request.license()));
    }

    private void validate(AdminProblemUpsertRequest request) {
        if (!StringUtils.hasText(request.title())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "题目标题不能为空");
        }
        if (!StringUtils.hasText(request.description())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "题面不能为空");
        }
        if (request.difficulty() == null
                || !DIFFICULTIES.contains(request.difficulty().trim().toUpperCase())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "难度必须是 EASY/MEDIUM/HARD");
        }
        int timeLimit = request.timeLimitMs() == null ? 1000 : request.timeLimitMs();
        if (timeLimit < 100 || timeLimit > 10000) {
            throw new BizException(ErrorCode.BAD_REQUEST, "时间限制必须在 100~10000 毫秒之间");
        }
        int memoryLimit = request.memoryLimitMb() == null ? 256 : request.memoryLimitMb();
        if (memoryLimit < 16 || memoryLimit > 1024) {
            throw new BizException(ErrorCode.BAD_REQUEST, "内存限制必须在 16~1024 MB 之间");
        }
        if (request.problemNo() != null && request.problemNo() <= 0) {
            throw new BizException(ErrorCode.BAD_REQUEST, "题号必须是正整数");
        }
        if (StringUtils.hasText(request.status())
                && !STATUSES.contains(request.status().trim().toUpperCase())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "状态参数不正确");
        }
    }

    private String normalizeStatus(String status) {
        if (!StringUtils.hasText(status)) {
            return "DRAFT";
        }
        String normalized = status.trim().toUpperCase();
        return STATUSES.contains(normalized) ? normalized : "DRAFT";
    }

    private void replaceSamples(Long problemId, List<SampleItem> samples) {
        sampleMapper.delete(new LambdaQueryWrapper<ProblemSample>().eq(ProblemSample::getProblemId, problemId));
        if (samples == null) {
            return;
        }
        int order = 0;
        for (SampleItem sample : samples) {
            if (sample == null || !StringUtils.hasText(sample.input()) || !StringUtils.hasText(sample.output())) {
                continue;
            }
            ProblemSample entity = new ProblemSample();
            entity.setProblemId(problemId);
            entity.setInput(sample.input());
            entity.setOutput(sample.output());
            entity.setExplanation(trimToNull(sample.explanation()));
            entity.setSortOrder(order++);
            sampleMapper.insert(entity);
        }
    }

    private void replaceTemplates(Long problemId, Map<String, String> templates) {
        templateMapper.delete(new LambdaQueryWrapper<ProblemCodeTemplate>()
                .eq(ProblemCodeTemplate::getProblemId, problemId));
        if (templates == null) {
            return;
        }
        for (Map.Entry<String, String> entry : templates.entrySet()) {
            if (!StringUtils.hasText(entry.getValue())) {
                continue;
            }
            ProblemCodeTemplate entity = new ProblemCodeTemplate();
            entity.setProblemId(problemId);
            entity.setLanguage(Language.fromCode(entry.getKey()).getCode());
            entity.setTemplate(entry.getValue());
            templateMapper.insert(entity);
        }
    }

    private void replaceTags(Long problemId, List<String> tags) {
        problemTagMapper.deleteByProblemId(problemId);
        if (tags == null) {
            return;
        }
        for (String raw : tags) {
            if (!StringUtils.hasText(raw)) {
                continue;
            }
            String name = raw.trim();
            Tag tag = tagMapper.selectOne(new LambdaQueryWrapper<Tag>().eq(Tag::getName, name));
            if (tag == null) {
                tag = new Tag();
                tag.setName(name);
                tagMapper.insert(tag);
            }
            problemTagMapper.insertIgnore(problemId, tag.getId());
        }
    }

    private AdminProblemDetail toDetail(Problem problem) {
        List<SampleItem> samples = sampleMapper.selectList(new LambdaQueryWrapper<ProblemSample>()
                        .eq(ProblemSample::getProblemId, problem.getId())
                        .orderByAsc(ProblemSample::getSortOrder))
                .stream()
                .map(sample -> new SampleItem(sample.getInput(), sample.getOutput(), sample.getExplanation()))
                .toList();

        Map<String, String> templates = new LinkedHashMap<>();
        templateMapper.selectList(new LambdaQueryWrapper<ProblemCodeTemplate>()
                        .eq(ProblemCodeTemplate::getProblemId, problem.getId()))
                .forEach(template -> templates.put(template.getLanguage(), template.getTemplate()));

        List<String> tags = loadTags(List.of(problem.getId())).getOrDefault(problem.getId(), List.of());
        List<AdminTestcaseItem> testcases = testcaseMapper.selectList(new LambdaQueryWrapper<ProblemTestcase>()
                        .eq(ProblemTestcase::getProblemId, problem.getId())
                        .orderByAsc(ProblemTestcase::getSortOrder))
                .stream()
                .map(this::toTestcaseItem)
                .toList();

        return new AdminProblemDetail(
                problem.getId(),
                problem.getProblemNo(),
                problem.getTitle(),
                problem.getDifficulty(),
                problem.getCategory(),
                problem.getSubcategory(),
                problem.getStatus(),
                problem.getDescription(),
                problem.getInputFormat(),
                problem.getOutputFormat(),
                problem.getConstraints(),
                problem.getExpectedComplexity(),
                problem.getTimeLimitMs(),
                problem.getMemoryLimitMb(),
                problem.getSource(),
                problem.getSourceUrl(),
                problem.getLicense(),
                tags,
                samples,
                templates,
                testcases);
    }

    private AdminTestcaseItem toTestcaseItem(ProblemTestcase testcase) {
        return new AdminTestcaseItem(
                testcase.getId(),
                testcase.getInputPath(),
                testcase.getOutputPath(),
                testcase.getInputSize(),
                testcase.getOutputSize(),
                testcase.getScore(),
                testcase.getSortOrder());
    }

    private Map<Long, List<String>> loadTags(List<Long> problemIds) {
        if (problemIds.isEmpty()) {
            return Map.of();
        }
        List<ProblemTagRow> rows = problemTagMapper.selectByProblemIds(problemIds);
        if (rows.isEmpty()) {
            return Map.of();
        }
        List<Long> tagIds = rows.stream().map(ProblemTagRow::getTagId).distinct().toList();
        Map<Long, String> names = new HashMap<>();
        tagMapper.selectBatchIds(tagIds).forEach(tag -> names.put(tag.getId(), tag.getName()));

        Map<Long, List<String>> result = new HashMap<>();
        for (ProblemTagRow row : rows) {
            String name = names.get(row.getTagId());
            if (name == null) {
                continue;
            }
            result.computeIfAbsent(row.getProblemId(), key -> new ArrayList<>()).add(name);
        }
        return result;
    }

    private Map<Long, Long> loadTestcaseCounts(List<Long> problemIds) {
        if (problemIds.isEmpty()) {
            return Map.of();
        }
        Map<Long, Long> counts = new HashMap<>();
        testcaseMapper.selectList(new LambdaQueryWrapper<ProblemTestcase>()
                        .in(ProblemTestcase::getProblemId, problemIds))
                .forEach(testcase -> counts.merge(testcase.getProblemId(), 1L, Long::sum));
        return counts;
    }

    private int nextSortOrder(Long problemId) {
        List<ProblemTestcase> existing = testcaseMapper.selectList(new LambdaQueryWrapper<ProblemTestcase>()
                .eq(ProblemTestcase::getProblemId, problemId));
        return existing.stream()
                .map(ProblemTestcase::getSortOrder)
                .filter(order -> order != null)
                .max(Comparator.naturalOrder())
                .orElse(-1) + 1;
    }

    private Path testcaseDir(Long problemId) {
        return Path.of(testcaseRoot).toAbsolutePath().normalize().resolve(String.valueOf(problemId));
    }

    private long sizeOf(Path path) {
        try {
            return Files.size(path);
        } catch (IOException ex) {
            return 0L;
        }
    }

    private void deleteFile(Path root, String relativePath) {
        if (!StringUtils.hasText(relativePath)) {
            return;
        }
        Path target = root.resolve(relativePath).normalize();
        if (!target.startsWith(root)) {
            return;
        }
        try {
            Files.deleteIfExists(target);
        } catch (IOException ignored) {
            // 文件删除失败不影响元数据清理
        }
    }

    private void deleteRecursively(Path path) {
        if (!Files.exists(path)) {
            return;
        }
        try (Stream<Path> walk = Files.walk(path)) {
            List<Path> items = walk.sorted(Comparator.reverseOrder()).toList();
            for (Path item : items) {
                Files.deleteIfExists(item);
            }
        } catch (IOException ignored) {
            // 目录清理失败不影响题目删除
        }
    }

    private String trimToNull(String value) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        return value.trim();
    }
}
