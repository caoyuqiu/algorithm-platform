package com.algojudge.judge;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class AlgojudgeJudgeApplication {

    public static void main(String[] args) {
        SpringApplication.run(AlgojudgeJudgeApplication.class, args);
    }
}
