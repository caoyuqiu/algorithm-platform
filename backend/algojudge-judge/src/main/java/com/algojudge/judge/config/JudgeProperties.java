package com.algojudge.judge.config;

import com.algojudge.common.enums.Language;
import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.Map;

/**
 * 判题 Worker 的运行参数。语言时间系数属于运行环境属性，不落库。
 */
@Data
@Component
@ConfigurationProperties(prefix = "algojudge.judge")
public class JudgeProperties {

    private String image = "algojudge/runner:24.04";
    private String workRoot = "../data/work";
    private String testcaseRoot = "../data/testcases";
    private String consumerName = "judge-local";
    private int maxOutputBytes = 2 * 1024 * 1024;
    private Map<String, Double> languageMultiplier = new HashMap<>();

    /** 未配置时回落到枚举里的默认系数。 */
    public double multiplierFor(Language language) {
        Double configured = languageMultiplier.get(language.getCode());
        return configured == null ? language.getTimeMultiplier() : configured;
    }
}
