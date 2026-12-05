package com.algojudge.server.security;

import com.algojudge.server.config.JwtProperties;
import com.algojudge.server.user.entity.User;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class JwtServiceTest {

    private static final String SECRET = "algojudge-test-secret-key-0123456789abcdef";

    @Test
    void generateAndParseToken() {
        JwtService jwtService = new JwtService(new JwtProperties(SECRET, 120));

        User user = new User();
        user.setId(7L);
        user.setUsername("demo");
        user.setRole("USER");

        String token = jwtService.generate(user);
        AuthUser parsed = jwtService.parse(token);

        assertEquals(7L, parsed.id());
        assertEquals("demo", parsed.username());
        assertEquals("USER", parsed.role());
        assertEquals(7200L, jwtService.accessTokenSeconds());
    }
}
