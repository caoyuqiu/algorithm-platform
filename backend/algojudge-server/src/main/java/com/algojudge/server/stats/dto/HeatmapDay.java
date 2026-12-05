package com.algojudge.server.stats.dto;

/** 热力图中的一天。 */
public record HeatmapDay(String date, int total, int accepted) {
}
