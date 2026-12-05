package com.algojudge.server.run.service;

import lombok.extern.slf4j.Slf4j;
import com.algojudge.common.docker.DockerRunner;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Comparator;
import java.util.stream.Stream;

/**
 * 清理自测遗留的工作目录。
 *
 * <p>Windows 上容器刚退出时文件句柄可能还没释放，单次删除会失败，
 * 这里按小时扫描，只回收超过 24 小时的目录。
 */
@Slf4j
@Component
public class StaleRunDirCleaner {

    private static final Duration MAX_AGE = Duration.ofHours(24);

    @Value("${algojudge.judge.work-root:../data/work}")
    private String workRoot;

    @Scheduled(initialDelayString = "PT2M", fixedDelayString = "PT1H")
    public void clean() {
        Path root = Path.of(workRoot).toAbsolutePath().normalize();
        if (!Files.isDirectory(root)) {
            return;
        }
        long threshold = System.currentTimeMillis() - MAX_AGE.toMillis();
        try (Stream<Path> list = Files.list(root)) {
            list.filter(Files::isDirectory)
                    .filter(path -> path.getFileName().toString().startsWith("run-"))
                    .filter(path -> isOlderThan(path, threshold))
                    .forEach(this::deleteQuietly);
        } catch (IOException ex) {
            log.warn("扫描自测工作目录失败 root={} error={}", root, ex.getMessage());
        }

        // 回收异常退出时残留的已停止容器（只处理 1 小时前的）
        if (DockerRunner.pruneStopped("algojudge=1", "1h")) {
            log.info("已回收过期的判题/自测容器");
        }
    }

    private boolean isOlderThan(Path path, long threshold) {
        try {
            return Files.getLastModifiedTime(path).toMillis() < threshold;
        } catch (IOException ex) {
            return false;
        }
    }

    private void deleteQuietly(Path path) {
        try (Stream<Path> walk = Files.walk(path)) {
            for (Path item : walk.sorted(Comparator.reverseOrder()).toList()) {
                Files.deleteIfExists(item);
            }
            log.info("已清理过期自测目录 {}", path.getFileName());
        } catch (IOException ex) {
            log.warn("清理过期自测目录失败 path={} error={}", path.getFileName(), ex.getMessage());
        }
    }
}
