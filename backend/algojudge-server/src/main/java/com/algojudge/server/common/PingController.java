package com.algojudge.server.common;

import com.algojudge.common.api.ApiResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;

/** 临时健康探针，阶段 1 验收用。 */
@RestController
@RequestMapping("/api/v1")
public class PingController {

    @GetMapping("/ping")
    public ApiResponse<Map<String, Object>> ping() {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("message", "pong");
        body.put("service", "algojudge-server");
        body.put("serverTime", Instant.now().toString());
        return ApiResponse.ok(body);
    }
}
