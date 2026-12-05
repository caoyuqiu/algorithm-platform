package com.algojudge.common.docker;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.TimeUnit;

/**
 * 用 create → start → inspect → remove 的方式跑一次性容器。
 *
 * <p>与 {@code docker run --rm} 的区别：容器结束后还能 inspect 到
 * {@code State.OOMKilled}，从而把「内存超限被杀」和「超时被杀」区分开。
 */
public final class DockerRunner {

    private DockerRunner() {
    }

    public record Result(int exitCode, boolean oomKilled, boolean timedOut, String output) {
    }

    /**
     * @param containerName 容器名，调用方负责保证唯一
     * @param createArgs    完整的 {@code docker create ...} 参数（含容器名）
     * @param waitMs        等待容器结束的最长时间
     */
    public static Result run(String containerName, List<String> createArgs, long waitMs) {
        Exec create = exec(createArgs, 30_000);
        if (create.exitCode() != 0) {
            return new Result(-1, false, false, "容器创建失败：" + create.output());
        }

        boolean timedOut = false;
        Exec start;
        try {
            start = exec(List.of("docker", "start", "-a", containerName), waitMs, () -> {
                // 超时由 exec 内部 destroy 处理，这里只负责记录
            });
            timedOut = start.timedOut();
        } finally {
            if (timedOut) {
                // 兜底：进程已被 destroy，容器可能还在跑
                exec(List.of("docker", "kill", containerName), 10_000);
            }
        }

        boolean oomKilled = false;
        int exitCode = start.exitCode();
        Exec inspect = exec(List.of("docker", "inspect", "-f",
                "{{.State.ExitCode}} {{.State.OOMKilled}}", containerName), 10_000);
        if (inspect.exitCode() == 0) {
            String[] parts = inspect.output().trim().split("\\s+");
            if (parts.length >= 2) {
                try {
                    exitCode = Integer.parseInt(parts[0]);
                    oomKilled = Boolean.parseBoolean(parts[1]);
                } catch (NumberFormatException ignored) {
                    // 解析失败时退回 start 的退出码
                }
            }
        }

        exec(List.of("docker", "rm", "-f", containerName), 10_000);
        return new Result(exitCode, oomKilled, timedOut, start.output());
    }

    /**
     * 清理带指定标签、且停止超过 {@code until} 的容器。
     * 只回收「已停止」的容器，不会影响正在运行或刚创建待启动的容器。
     */
    public static boolean pruneStopped(String label, String until) {
        Exec result = exec(List.of("docker", "container", "prune", "-f",
                "--filter", "label=" + label,
                "--filter", "until=" + until), 60_000);
        if (result.exitCode() != 0) {
            return false;
        }
        return !result.output().isBlank();
    }

    private static Exec exec(List<String> command, long timeoutMs) {
        return exec(command, timeoutMs, () -> {
        });
    }

    private static Exec exec(List<String> command, long timeoutMs, Runnable onTimeout) {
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
                onTimeout.run();
                process.destroyForcibly();
                process.waitFor(2, TimeUnit.SECONDS);
                reader.join(500);
                return new Exec(-1, output.toString(StandardCharsets.UTF_8), true);
            }
            reader.join(1000);
            return new Exec(process.exitValue(), output.toString(StandardCharsets.UTF_8), false);
        } catch (Exception ex) {
            if (process != null) {
                process.destroyForcibly();
            }
            return new Exec(-1, "docker 调用失败：" + ex.getMessage(), false);
        }
    }

    private record Exec(int exitCode, String output, boolean timedOut) {
    }
}
