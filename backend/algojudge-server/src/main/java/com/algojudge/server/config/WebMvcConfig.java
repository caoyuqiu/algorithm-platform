package com.algojudge.server.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.ClassPathResource;
import org.springframework.core.io.Resource;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import org.springframework.web.servlet.resource.PathResourceResolver;

import java.io.IOException;
import java.nio.file.Paths;

/** 上传目录静态映射；桌面版把前端 dist 打进 static/ 后由这里做单页应用回落。 */
@Configuration
public class WebMvcConfig implements WebMvcConfigurer {

    @Value("${algojudge.storage.upload-dir:../data/uploads}")
    private String uploadDir;

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        // 不用 toUri()：中文路径经百分号编码后 Spring 解析文件会失败，直接用绝对路径字符串
        String abs = Paths.get(uploadDir).toAbsolutePath().normalize().toString().replace("\\", "/");
        registry.addResourceHandler("/api/v1/uploads/**")
                .addResourceLocations("file:" + abs + "/");

        // 桌面版：index.html 存在时托管前端，并把非静态、非 API 路径回落到 index.html
        ClassPathResource index = new ClassPathResource("static/index.html");
        if (index.exists()) {
            registry.addResourceHandler("/**")
                    .addResourceLocations("classpath:/static/")
                    .resourceChain(true)
                    .addResolver(new PathResourceResolver() {
                        @Override
                        protected Resource getResource(String resourcePath, Resource location) throws IOException {
                            Resource requested = location.createRelative(resourcePath);
                            if (requested.exists() && requested.isReadable()) {
                                return requested;
                            }
                            if (resourcePath.startsWith("api/") || resourcePath.startsWith("actuator/")) {
                                return null;
                            }
                            return index;
                        }
                    });
        }
    }
}
