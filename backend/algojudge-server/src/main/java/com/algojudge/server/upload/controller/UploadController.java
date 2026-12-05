package com.algojudge.server.upload.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.security.AuthUser;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Set;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/upload")
@RequiredArgsConstructor
public class UploadController {

    private static final Set<String> ALLOWED_TYPES =
            Set.of("image/jpeg", "image/png", "image/gif", "image/webp");
    private static final long MAX_SIZE = 2L * 1024 * 1024; // 2MB

    @Value("${algojudge.storage.upload-dir:../data/uploads}")
    private String uploadDir;

    public record UploadResponse(String url) {
    }

    @PostMapping("/avatar")
    public ApiResponse<UploadResponse> uploadAvatar(@AuthenticationPrincipal AuthUser user,
                                                    @RequestParam("file") MultipartFile file) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        if (file == null || file.isEmpty()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "请选择图片文件");
        }
        String contentType = file.getContentType();
        if (contentType == null || !ALLOWED_TYPES.contains(contentType)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "仅支持 JPG / PNG / GIF / WebP 格式");
        }
        if (file.getSize() > MAX_SIZE) {
            throw new BizException(ErrorCode.BAD_REQUEST, "图片大小不能超过 2MB");
        }
        String ext = switch (contentType) {
            case "image/jpeg" -> ".jpg";
            case "image/png" -> ".png";
            case "image/gif" -> ".gif";
            case "image/webp" -> ".webp";
            default -> "";
        };
        String filename = UUID.randomUUID().toString().replace("-", "") + ext;
        try {
            Path dir = Paths.get(uploadDir).toAbsolutePath().resolve("avatars");
            Files.createDirectories(dir);
            file.transferTo(dir.resolve(filename));
        } catch (IOException ex) {
            throw new BizException(ErrorCode.INTERNAL_ERROR, "图片保存失败");
        }
        return ApiResponse.ok(new UploadResponse("/api/v1/uploads/avatars/" + filename));
    }
}
