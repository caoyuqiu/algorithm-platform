package com.algojudge.server.problem.service;

import com.algojudge.server.problem.dto.CategoryNode;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.entity.ProblemCategory;
import com.algojudge.server.problem.mapper.ProblemCategoryMapper;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** 题库分类树：只统计已发布且已归类的题目。 */
@Service
@RequiredArgsConstructor
public class ProblemCategoryService {

    private final ProblemCategoryMapper categoryMapper;
    private final ProblemMapper problemMapper;

    public List<CategoryNode> tree() {
        List<ProblemCategory> categories = categoryMapper.selectList(
                new LambdaQueryWrapper<ProblemCategory>()
                        .orderByAsc(ProblemCategory::getSortOrder)
                        .orderByAsc(ProblemCategory::getId));
        if (categories.isEmpty()) {
            return List.of();
        }

        Map<String, Long> counts = loadCounts();
        Map<Long, List<ProblemCategory>> childrenByParent = new HashMap<>();
        List<ProblemCategory> parents = new ArrayList<>();
        for (ProblemCategory category : categories) {
            if (category.getParentId() == null) {
                parents.add(category);
            } else {
                childrenByParent.computeIfAbsent(category.getParentId(), key -> new ArrayList<>()).add(category);
            }
        }

        List<CategoryNode> result = new ArrayList<>();
        for (ProblemCategory parent : parents) {
            List<CategoryNode> children = new ArrayList<>();
            long parentCount = 0;
            for (ProblemCategory child : childrenByParent.getOrDefault(parent.getId(), List.of())) {
                long count = counts.getOrDefault(key(parent.getName(), child.getName()), 0L);
                if (count == 0) {
                    continue;
                }
                parentCount += count;
                children.add(new CategoryNode(child.getName(), count, List.of()));
            }
            if (parentCount == 0) {
                continue;
            }
            result.add(new CategoryNode(parent.getName(), parentCount, children));
        }
        return result;
    }

    private Map<String, Long> loadCounts() {
        QueryWrapper<Problem> wrapper = new QueryWrapper<>();
        wrapper.select("category", "subcategory", "COUNT(*) AS cnt")
                .eq("status", "PUBLISHED")
                .isNotNull("category")
                .groupBy("category", "subcategory");

        Map<String, Long> counts = new HashMap<>();
        for (Map<String, Object> row : problemMapper.selectMaps(wrapper)) {
            Map<String, Object> normalized = new LinkedHashMap<>();
            row.forEach((name, value) -> normalized.put(name.toLowerCase(), value));
            Object category = normalized.get("category");
            if (category == null) {
                continue;
            }
            String subcategory = normalized.get("subcategory") == null
                    ? "" : normalized.get("subcategory").toString();
            Object rawCount = normalized.get("cnt");
            long count = rawCount instanceof Number number ? number.longValue() : 0L;
            counts.merge(key(category.toString(), subcategory), count, Long::sum);
        }
        return counts;
    }

    private String key(String category, String subcategory) {
        return category + "\u0000" + subcategory;
    }
}
