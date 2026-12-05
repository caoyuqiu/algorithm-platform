package com.algojudge.server.problem.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.problem.dto.AdminProblemDetail;
import com.algojudge.server.problem.dto.AdminProblemSummary;
import com.algojudge.server.problem.dto.AdminProblemUpsertRequest;
import com.algojudge.server.problem.dto.AdminTestcaseItem;
import com.algojudge.server.problem.service.AdminProblemService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@RestController
@RequestMapping("/api/v1/admin/problems")
@RequiredArgsConstructor
public class AdminProblemController {

    private final AdminProblemService adminProblemService;

    @GetMapping
    public ApiResponse<PageResult<AdminProblemSummary>> list(@AuthenticationPrincipal AuthUser user,
                                                             @RequestParam(defaultValue = "1") int page,
                                                             @RequestParam(defaultValue = "20") int size,
                                                             @RequestParam(required = false) String keyword,
                                                             @RequestParam(required = false) String difficulty,
                                                             @RequestParam(required = false) String status) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.list(page, size, keyword, difficulty, status));
    }

    @GetMapping("/{id}")
    public ApiResponse<AdminProblemDetail> detail(@AuthenticationPrincipal AuthUser user,
                                                  @PathVariable Long id) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.detail(id));
    }

    @PostMapping
    public ApiResponse<AdminProblemDetail> create(@AuthenticationPrincipal AuthUser user,
                                                  @Valid @RequestBody AdminProblemUpsertRequest request) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.create(user.id(), request));
    }

    @PutMapping("/{id}")
    public ApiResponse<AdminProblemDetail> update(@AuthenticationPrincipal AuthUser user,
                                                  @PathVariable Long id,
                                                  @Valid @RequestBody AdminProblemUpsertRequest request) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.update(id, request));
    }

    @PostMapping("/{id}/publish")
    public ApiResponse<Void> publish(@AuthenticationPrincipal AuthUser user,
                                     @PathVariable Long id,
                                     @RequestBody PublishRequest request) {
        requireAdmin(user);
        adminProblemService.publish(id, request.published());
        return ApiResponse.ok();
    }

    @DeleteMapping("/{id}")
    public ApiResponse<Void> delete(@AuthenticationPrincipal AuthUser user, @PathVariable Long id) {
        requireAdmin(user);
        adminProblemService.delete(id);
        return ApiResponse.ok();
    }

    @GetMapping("/{id}/testcases")
    public ApiResponse<List<AdminTestcaseItem>> testcases(@AuthenticationPrincipal AuthUser user,
                                                          @PathVariable Long id) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.testcases(id));
    }

    @PostMapping("/{id}/testcases")
    public ApiResponse<AdminTestcaseItem> uploadTestcase(@AuthenticationPrincipal AuthUser user,
                                                         @PathVariable Long id,
                                                         @RequestParam("input") MultipartFile input,
                                                         @RequestParam("output") MultipartFile output,
                                                         @RequestParam(defaultValue = "10") int score) {
        requireAdmin(user);
        return ApiResponse.ok(adminProblemService.uploadTestcase(id, input, output, score));
    }

    @DeleteMapping("/{id}/testcases/{testcaseId}")
    public ApiResponse<Void> deleteTestcase(@AuthenticationPrincipal AuthUser user,
                                            @PathVariable Long id,
                                            @PathVariable Long testcaseId) {
        requireAdmin(user);
        adminProblemService.deleteTestcase(id, testcaseId);
        return ApiResponse.ok();
    }

    public record PublishRequest(boolean published) {
    }

    private void requireAdmin(AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        if (!"ADMIN".equals(user.role())) {
            throw new BizException(ErrorCode.FORBIDDEN, "只有管理员可以管理题库");
        }
    }
}
