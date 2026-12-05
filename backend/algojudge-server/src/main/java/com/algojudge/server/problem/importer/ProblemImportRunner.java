package com.algojudge.server.problem.importer;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;

/**
 * 命令行导入器。正常启动时 import-problems 为空，不会执行。
 *
 * <pre>
 * java -jar algojudge-server.jar --import-problems=../data/problems
 * </pre>
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class ProblemImportRunner implements ApplicationRunner {

    private final ObjectMapper objectMapper;
    private final ProblemImportService importService;

    @Value("${import-problems:}")
    private String importDir;

    @Value("${algojudge.storage.testcase-root:../data/testcases}")
    private String testcaseRoot;

    @Override
    public void run(ApplicationArguments args) throws Exception {
        if (!StringUtils.hasText(importDir)) {
            return;
        }
        Path root = Path.of(importDir).toAbsolutePath().normalize();
        if (!Files.isDirectory(root)) {
            throw new IllegalStateException("导入目录不存在: " + root);
        }

        List<Path> problemDirs;
        try (Stream<Path> stream = Files.list(root)) {
            problemDirs = stream.filter(Files::isDirectory)
                    .sorted(Comparator.comparing(path -> path.getFileName().toString()))
                    .toList();
        }

        int imported = 0;
        int failed = 0;
        for (Path dir : problemDirs) {
            Path metaPath = dir.resolve("meta.json");
            if (!Files.exists(metaPath)) {
                log.warn("跳过 {}：缺少 meta.json", dir.getFileName());
                continue;
            }
            try {
                ImportProblemPayload payload = objectMapper.readValue(metaPath.toFile(), ImportProblemPayload.class);
                Path statementPath = dir.resolve("statement.md");
                String statement = Files.exists(statementPath)
                        ? Files.readString(statementPath, StandardCharsets.UTF_8)
                        : null;
                Path testsDir = dir.resolve("tests");
                Path storageRoot = Path.of(testcaseRoot).toAbsolutePath().normalize();
                importService.importOne(payload, statement, testsDir, storageRoot);
                imported++;
                log.info("导入题目 #{} {}", payload.problemNo(), payload.title());
            } catch (Exception ex) {
                failed++;
                log.error("导入失败 {}：{}", dir.getFileName(), ex.getMessage(), ex);
            }
        }

        log.info("题目导入完成：成功 {} 道，失败 {} 道，目录 {}", imported, failed, root);
        if (failed > 0) {
            throw new IllegalStateException("有 " + failed + " 道题目导入失败，请检查日志");
        }
    }
}
