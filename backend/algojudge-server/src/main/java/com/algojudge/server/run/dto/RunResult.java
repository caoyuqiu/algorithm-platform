package com.algojudge.server.run.dto;

/**
 * 自测结果。只回显选手程序自己的输出，不涉及任何隐藏测试点。
 */
public record RunResult(
        String status,
        String stdout,
        String stderr,
        Integer timeMs,
        Integer memoryKb,
        String message
) {
}
