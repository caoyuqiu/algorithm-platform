package com.algojudge.server.community.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.community.dto.ModerationRequest;
import com.algojudge.server.community.dto.PostCreateRequest;
import com.algojudge.server.community.dto.PostDetail;
import com.algojudge.server.community.dto.PostSummary;
import com.algojudge.server.community.dto.PostVoteRequest;
import com.algojudge.server.community.dto.PostVoteResponse;
import com.algojudge.server.community.service.PostService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1")
@RequiredArgsConstructor
public class PostController {

    private final PostService postService;

    @GetMapping("/posts")
    public ApiResponse<PageResult<PostSummary>> feed(@AuthenticationPrincipal AuthUser user,
                                                     @RequestParam(required = false) String type,
                                                     @RequestParam(defaultValue = "new") String sort,
                                                     @RequestParam(required = false) Integer problemNo,
                                                     @RequestParam(required = false) String keyword,
                                                     @RequestParam(defaultValue = "1") int page,
                                                     @RequestParam(defaultValue = "12") int size) {
        return ApiResponse.ok(postService.listAll(type, sort, problemNo, keyword, page, size, user));
    }

    @GetMapping("/problems/{problemNo}/solutions")
    public ApiResponse<PageResult<PostSummary>> listSolutions(@PathVariable Integer problemNo,
                                                              @RequestParam(defaultValue = "new") String sort,
                                                              @RequestParam(defaultValue = "1") int page,
                                                              @RequestParam(defaultValue = "10") int size,
                                                              @AuthenticationPrincipal AuthUser user) {
        return ApiResponse.ok(postService.list(problemNo, PostService.TYPE_SOLUTION, sort, page, size, user));
    }

    @PostMapping("/problems/{problemNo}/solutions")
    public ApiResponse<PostDetail> createSolution(@AuthenticationPrincipal AuthUser user,
                                                  @PathVariable Integer problemNo,
                                                  @Valid @RequestBody PostCreateRequest request) {
        requireLogin(user);
        return ApiResponse.ok(postService.create(problemNo, PostService.TYPE_SOLUTION, user.id(), request));
    }

    @GetMapping("/problems/{problemNo}/discussions")
    public ApiResponse<PageResult<PostSummary>> listDiscussions(@PathVariable Integer problemNo,
                                                                @RequestParam(defaultValue = "new") String sort,
                                                                @RequestParam(defaultValue = "1") int page,
                                                                @RequestParam(defaultValue = "10") int size,
                                                                @AuthenticationPrincipal AuthUser user) {
        return ApiResponse.ok(postService.list(problemNo, PostService.TYPE_DISCUSSION, sort, page, size, user));
    }

    @PostMapping("/problems/{problemNo}/discussions")
    public ApiResponse<PostDetail> createDiscussion(@AuthenticationPrincipal AuthUser user,
                                                    @PathVariable Integer problemNo,
                                                    @Valid @RequestBody PostCreateRequest request) {
        requireLogin(user);
        return ApiResponse.ok(postService.create(problemNo, PostService.TYPE_DISCUSSION, user.id(), request));
    }

    @GetMapping("/posts/{postId}")
    public ApiResponse<PostDetail> detail(@AuthenticationPrincipal AuthUser user, @PathVariable Long postId) {
        return ApiResponse.ok(postService.detail(postId, user));
    }

    @DeleteMapping("/posts/{postId}")
    public ApiResponse<Void> delete(@AuthenticationPrincipal AuthUser user, @PathVariable Long postId) {
        requireLogin(user);
        postService.delete(postId, user);
        return ApiResponse.ok();
    }

    @PostMapping("/posts/{postId}/vote")
    public ApiResponse<PostVoteResponse> vote(@AuthenticationPrincipal AuthUser user,
                                              @PathVariable Long postId,
                                              @Valid @RequestBody PostVoteRequest request) {
        requireLogin(user);
        return ApiResponse.ok(postService.vote(postId, user.id(), request.value()));
    }

    @PostMapping("/posts/{postId}/view")
    public ApiResponse<Void> view(@PathVariable Long postId) {
        postService.view(postId);
        return ApiResponse.ok();
    }

    @PatchMapping("/posts/{postId}/moderation")
    public ApiResponse<PostDetail> moderate(@AuthenticationPrincipal AuthUser user,
                                            @PathVariable Long postId,
                                            @RequestBody ModerationRequest request) {
        requireLogin(user);
        return ApiResponse.ok(postService.moderate(postId, user, request));
    }

    private void requireLogin(AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
    }
}
