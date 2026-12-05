package com.algojudge.server.community.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.community.dto.CommentCreateRequest;
import com.algojudge.server.community.dto.CommentLikeResponse;
import com.algojudge.server.community.dto.CommentView;
import com.algojudge.server.community.service.CommentService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1")
@RequiredArgsConstructor
public class CommentController {

    private final CommentService commentService;

    @GetMapping("/posts/{postId}/comments")
    public ApiResponse<PageResult<CommentView>> list(@AuthenticationPrincipal AuthUser user,
                                                     @PathVariable Long postId,
                                                     @RequestParam(defaultValue = "1") int page,
                                                     @RequestParam(defaultValue = "20") int size) {
        return ApiResponse.ok(commentService.list(postId, page, size,
                user == null ? null : user.id()));
    }

    @PostMapping("/posts/{postId}/comments")
    public ApiResponse<CommentView> create(@AuthenticationPrincipal AuthUser user,
                                           @PathVariable Long postId,
                                           @Valid @RequestBody CommentCreateRequest request) {
        requireLogin(user);
        return ApiResponse.ok(commentService.create(postId, user.id(), request));
    }

    @DeleteMapping("/comments/{commentId}")
    public ApiResponse<Void> delete(@AuthenticationPrincipal AuthUser user, @PathVariable Long commentId) {
        requireLogin(user);
        commentService.delete(commentId, user);
        return ApiResponse.ok();
    }

    @PostMapping("/comments/{commentId}/like")
    public ApiResponse<CommentLikeResponse> like(@AuthenticationPrincipal AuthUser user,
                                                 @PathVariable Long commentId) {
        requireLogin(user);
        return ApiResponse.ok(commentService.like(commentId, user.id()));
    }

    private void requireLogin(AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
    }
}
