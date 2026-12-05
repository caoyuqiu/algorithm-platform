package com.algojudge.server.favorite.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.favorite.dto.FavoriteStatusResponse;
import com.algojudge.server.favorite.entity.Favorite;
import com.algojudge.server.favorite.mapper.FavoriteMapper;
import com.algojudge.server.problem.dto.ProblemSummary;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.problem.service.ProblemService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
public class FavoriteService {

    private final FavoriteMapper favoriteMapper;
    private final ProblemMapper problemMapper;
    private final ProblemService problemService;

    public FavoriteStatusResponse toggle(Long userId, Integer problemNo) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo)
                .eq(Problem::getStatus, "PUBLISHED"));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在或未发布");
        }
        Long problemId = problem.getId();
        LambdaQueryWrapper<Favorite> wrapper = new LambdaQueryWrapper<Favorite>()
                .eq(Favorite::getUserId, userId)
                .eq(Favorite::getProblemId, problemId);
        Favorite existing = favoriteMapper.selectOne(wrapper);
        if (existing != null) {
            favoriteMapper.delete(wrapper);
            return new FavoriteStatusResponse(false);
        }
        Favorite fav = new Favorite();
        fav.setUserId(userId);
        fav.setProblemId(problemId);
        try {
            favoriteMapper.insert(fav);
        } catch (DuplicateKeyException ex) {
            // 并发重复点击：已被另一请求插入，视为已收藏
            return new FavoriteStatusResponse(true);
        }
        return new FavoriteStatusResponse(true);
    }

    public FavoriteStatusResponse status(Long userId, Integer problemNo) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo));
        if (problem == null) {
            return new FavoriteStatusResponse(false);
        }
        Long count = favoriteMapper.selectCount(new LambdaQueryWrapper<Favorite>()
                .eq(Favorite::getUserId, userId)
                .eq(Favorite::getProblemId, problem.getId()));
        return new FavoriteStatusResponse(count != null && count > 0);
    }

    public PageResult<ProblemSummary> list(Long userId, int page, int size) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(100, Math.max(1, size));
        long total = favoriteMapper.selectCount(new LambdaQueryWrapper<Favorite>()
                .eq(Favorite::getUserId, userId));
        if (total == 0) {
            return PageResult.of(List.of(), 0, safePage, safeSize);
        }
        Page<Favorite> result = favoriteMapper.selectPage(new Page<>(safePage, safeSize),
                new LambdaQueryWrapper<Favorite>()
                        .eq(Favorite::getUserId, userId)
                        .orderByDesc(Favorite::getCreatedAt));
        List<Long> problemIds = result.getRecords().stream().map(Favorite::getProblemId).toList();
        List<ProblemSummary> items = problemService.summariesByIds(problemIds);
        return PageResult.of(items, total, safePage, safeSize);
    }
}
