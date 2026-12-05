package com.algojudge.server.problem.importer;

import com.algojudge.common.enums.Language;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.entity.ProblemCodeTemplate;
import com.algojudge.server.problem.entity.ProblemSample;
import com.algojudge.server.problem.entity.ProblemTestcase;
import com.algojudge.server.problem.entity.Tag;
import com.algojudge.server.problem.mapper.ProblemCodeTemplateMapper;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.problem.mapper.ProblemSampleMapper;
import com.algojudge.server.problem.mapper.ProblemTagMapper;
import com.algojudge.server.problem.mapper.ProblemTestcaseMapper;
import com.algojudge.server.problem.mapper.TagMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

/** 按 problemNo 幂等导入一道题：更新题面、样例、模板和标签。 */
@Service
@RequiredArgsConstructor
public class ProblemImportService {

    private static final Set<String> DIFFICULTIES = Set.of("EASY", "MEDIUM", "HARD");

    private final ProblemMapper problemMapper;
    private final ProblemSampleMapper sampleMapper;
    private final ProblemCodeTemplateMapper templateMapper;
    private final ProblemTestcaseMapper testcaseMapper;
    private final TagMapper tagMapper;
    private final ProblemTagMapper problemTagMapper;

    @Transactional
    public void importOne(ImportProblemPayload payload, String statementOverride,
                          Path testsDir, Path testcaseRoot) {
        validate(payload);
        String description = StringUtils.hasText(statementOverride) ? statementOverride : payload.description();
        if (!StringUtils.hasText(description)) {
            throw new IllegalArgumentException("缺少题面：statement.md 或 meta.json.description");
        }
        description = description.replace("<!-- translated:zh -->", "").trim();

        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, payload.problemNo()));
        boolean isNew = problem == null;
        if (isNew) {
            problem = new Problem();
            problem.setProblemNo(payload.problemNo());
        }

        problem.setTitle(payload.title().trim());
        problem.setDifficulty(payload.difficulty());
        problem.setCategory(StringUtils.hasText(payload.category()) ? payload.category().trim() : null);
        problem.setSubcategory(StringUtils.hasText(payload.subcategory()) ? payload.subcategory().trim() : null);
        problem.setDescription(description);
        problem.setInputFormat(payload.inputFormat());
        problem.setOutputFormat(payload.outputFormat());
        problem.setConstraints(payload.constraints());
        problem.setExpectedComplexity(payload.expectedComplexity());
        problem.setTimeLimitMs(payload.timeLimitMs() == null ? 1000 : payload.timeLimitMs());
        problem.setMemoryLimitMb(payload.memoryLimitMb() == null ? 256 : payload.memoryLimitMb());
        problem.setSource(StringUtils.hasText(payload.source()) ? payload.source().trim() : "APPS");
        problem.setLicense(payload.license());
        problem.setSourceUrl(payload.sourceUrl());
        problem.setStatus("DRAFT".equalsIgnoreCase(payload.status()) ? "DRAFT" : "PUBLISHED");
        problem.setCreatedBy(null);

        if (isNew) {
            problemMapper.insert(problem);
        } else {
            problemMapper.updateById(problem);
        }

        importSamples(problem.getId(), payload.samples());
        importTemplates(problem.getId(), payload.templates());
        importTags(problem.getId(), payload.tags());
        importTestcases(problem.getId(), testsDir, testcaseRoot);
    }

    private void importTestcases(Long problemId, Path testsDir, Path testcaseRoot) {
        if (testsDir == null || !Files.isDirectory(testsDir)) {
            return;
        }
        try {
            testcaseMapper.delete(new LambdaQueryWrapper<ProblemTestcase>()
                    .eq(ProblemTestcase::getProblemId, problemId));

            Path targetDir = testcaseRoot.resolve(String.valueOf(problemId));
            deleteRecursively(targetDir);
            Files.createDirectories(targetDir);

            List<Path> inputs;
            try (Stream<Path> stream = Files.list(testsDir)) {
                inputs = stream
                        .filter(path -> path.getFileName().toString().endsWith(".in"))
                        .sorted(Comparator.comparing(path -> path.getFileName().toString()))
                        .toList();
            }

            int order = 0;
            for (Path input : inputs) {
                String fileName = input.getFileName().toString();
                String baseName = fileName.substring(0, fileName.length() - 3);
                Path output = testsDir.resolve(baseName + ".out");
                if (!Files.exists(output)) {
                    continue;
                }
                Path targetInput = targetDir.resolve(fileName);
                Path targetOutput = targetDir.resolve(baseName + ".out");
                Files.copy(input, targetInput, StandardCopyOption.REPLACE_EXISTING);
                Files.copy(output, targetOutput, StandardCopyOption.REPLACE_EXISTING);

                ProblemTestcase testcase = new ProblemTestcase();
                testcase.setProblemId(problemId);
                testcase.setInputPath(problemId + "/" + fileName);
                testcase.setOutputPath(problemId + "/" + baseName + ".out");
                testcase.setInputSize((int) Math.min(Files.size(targetInput), Integer.MAX_VALUE));
                testcase.setOutputSize((int) Math.min(Files.size(targetOutput), Integer.MAX_VALUE));
                testcase.setScore(10);
                testcase.setSortOrder(order++);
                testcaseMapper.insert(testcase);
            }
        } catch (IOException ex) {
            throw new IllegalStateException("导入测试点失败: " + problemId, ex);
        }
    }

    private void deleteRecursively(Path path) throws IOException {
        if (!Files.exists(path)) {
            return;
        }
        try (Stream<Path> walk = Files.walk(path)) {
            for (Path item : walk.sorted(Comparator.reverseOrder()).toList()) {
                Files.deleteIfExists(item);
            }
        }
    }

    private void importSamples(Long problemId, List<ImportSample> samples) {
        sampleMapper.delete(new LambdaQueryWrapper<ProblemSample>().eq(ProblemSample::getProblemId, problemId));
        if (samples == null) {
            return;
        }
        int order = 0;
        for (ImportSample sample : samples) {
            if (sample == null || sample.input() == null || sample.output() == null) {
                continue;
            }
            ProblemSample entity = new ProblemSample();
            entity.setProblemId(problemId);
            entity.setInput(sample.input());
            entity.setOutput(sample.output());
            entity.setExplanation(sample.explanation());
            entity.setSortOrder(order++);
            sampleMapper.insert(entity);
        }
    }

    private void importTemplates(Long problemId, Map<String, String> templates) {
        templateMapper.delete(new LambdaQueryWrapper<ProblemCodeTemplate>()
                .eq(ProblemCodeTemplate::getProblemId, problemId));
        if (templates == null) {
            return;
        }
        for (Map.Entry<String, String> entry : templates.entrySet()) {
            if (!StringUtils.hasText(entry.getValue())) {
                continue;
            }
            String code = Language.fromCode(entry.getKey()).getCode();
            ProblemCodeTemplate entity = new ProblemCodeTemplate();
            entity.setProblemId(problemId);
            entity.setLanguage(code);
            entity.setTemplate(entry.getValue());
            templateMapper.insert(entity);
        }
    }

    private void importTags(Long problemId, List<String> tags) {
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

    private void validate(ImportProblemPayload payload) {
        if (payload.problemNo() == null || payload.problemNo() <= 0) {
            throw new IllegalArgumentException("problemNo 必须是正整数");
        }
        if (!StringUtils.hasText(payload.title())) {
            throw new IllegalArgumentException("title 不能为空");
        }
        if (!DIFFICULTIES.contains(payload.difficulty())) {
            throw new IllegalArgumentException("difficulty 必须是 EASY/MEDIUM/HARD");
        }
        int timeLimit = payload.timeLimitMs() == null ? 1000 : payload.timeLimitMs();
        int memoryLimit = payload.memoryLimitMb() == null ? 256 : payload.memoryLimitMb();
        if (timeLimit < 100 || timeLimit > 10000) {
            throw new IllegalArgumentException("timeLimitMs 必须在 100~10000 之间");
        }
        if (memoryLimit < 16 || memoryLimit > 1024) {
            throw new IllegalArgumentException("memoryLimitMb 必须在 16~1024 之间");
        }
    }
}
