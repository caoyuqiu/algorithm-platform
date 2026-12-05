package com.algojudge.server;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.scheduling.annotation.EnableScheduling;

import java.util.Arrays;

@SpringBootApplication
@ConfigurationPropertiesScan
@EnableScheduling
public class AlgojudgeServerApplication {

    public static void main(String[] args) {
        boolean importMode = Arrays.stream(args).anyMatch(arg -> arg.startsWith("--import-problems="));

        SpringApplication application = new SpringApplication(AlgojudgeServerApplication.class);
        application.setWebApplicationType(importMode ? WebApplicationType.NONE : WebApplicationType.SERVLET);
        ConfigurableApplicationContext context = application.run(args);

        if (importMode) {
            System.exit(SpringApplication.exit(context, () -> 0));
        }
    }
}
