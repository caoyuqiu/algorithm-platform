package com.algojudge.common.api;

import java.util.List;

/** 通用分页结果。page 从 1 开始。 */
public record PageResult<T>(List<T> items, long total, int page, int size) {

    public static <T> PageResult<T> of(List<T> items, long total, int page, int size) {
        return new PageResult<>(items, total, page, size);
    }
}
