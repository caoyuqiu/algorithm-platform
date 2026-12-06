package com.algojudge.server.problem.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.server.problem.dto.CategoryNode;
import com.algojudge.server.problem.dto.ProblemDetail;
import com.algojudge.server.problem.dto.ProblemNavigation;
import com.algojudge.server.problem.dto.ProblemSummary;
import com.algojudge.server.problem.service.ProblemCategoryService;
import com.algojudge.server.problem.service.ProblemService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/problems")
@RequiredArgsConstructor
public class ProblemController {

    private final ProblemService problemService;
    private final ProblemCategoryService categoryService;

    @GetMapping
    public ApiResponse<PageResult<ProblemSummary>> list(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String difficulty,
            @RequestParam(required = false) String category,
            @RequestParam(required = false) String subcategory,
            @RequestParam(required = false) String tag) {
        return ApiResponse.ok(problemService.list(page, size, keyword, difficulty, category, subcategory, tag));
    }

    @GetMapping("/categories")
    public ApiResponse<List<CategoryNode>> categories() {
        return ApiResponse.ok(categoryService.tree());
    }

    @GetMapping("/daily")
    public ApiResponse<ProblemDetail> daily() {
        return ApiResponse.ok(problemService.daily());
    }

    /** 随机一题：筛选参数与列表一致，exclude 传最近抽过的题号用于去重。 */
    @GetMapping("/random")
    public ApiResponse<ProblemDetail> random(
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String difficulty,
            @RequestParam(required = false) String category,
            @RequestParam(required = false) String subcategory,
            @RequestParam(required = false) List<Integer> exclude) {
        return ApiResponse.ok(problemService.random(keyword, difficulty, category, subcategory, exclude));
    }

    @GetMapping("/{problemNo}")
    public ApiResponse<ProblemDetail> detail(@PathVariable Integer problemNo,
                                             @RequestParam(required = false) Long contestId) {
        return ApiResponse.ok(problemService.detail(problemNo, contestId));
    }

    @GetMapping("/{problemNo}/navigation")
    public ApiResponse<ProblemNavigation> navigation(@PathVariable Integer problemNo) {
        return ApiResponse.ok(problemService.navigation(problemNo));
    }
}
