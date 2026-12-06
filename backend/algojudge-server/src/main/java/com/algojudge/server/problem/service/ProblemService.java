package com.algojudge.server.problem.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.contest.entity.Contest;
import com.algojudge.server.contest.entity.ContestProblem;
import com.algojudge.server.contest.mapper.ContestMapper;
import com.algojudge.server.contest.mapper.ContestProblemMapper;
import com.algojudge.server.problem.dto.ProblemDetail;
import com.algojudge.server.problem.dto.ProblemNavigation;
import com.algojudge.server.problem.dto.ProblemSummary;
import com.algojudge.server.problem.dto.SampleItem;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.entity.ProblemCodeTemplate;
import com.algojudge.server.problem.entity.ProblemSample;
import com.algojudge.server.problem.entity.ProblemTagRow;
import com.algojudge.server.problem.entity.Tag;
import com.algojudge.server.problem.mapper.ProblemCodeTemplateMapper;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.problem.mapper.ProblemNavMapper;
import com.algojudge.server.problem.mapper.ProblemNavRow;
import com.algojudge.server.problem.mapper.ProblemSampleMapper;
import com.algojudge.server.problem.mapper.ProblemTagMapper;
import com.algojudge.server.problem.mapper.TagMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;

@Service
@RequiredArgsConstructor
public class ProblemService {

    private static final Set<String> DIFFICULTIES = Set.of("EASY", "MEDIUM", "HARD");

    private final ProblemMapper problemMapper;
    private final ProblemNavMapper problemNavMapper;
    private final ProblemSampleMapper sampleMapper;
    private final ProblemCodeTemplateMapper templateMapper;
    private final TagMapper tagMapper;
    private final ProblemTagMapper problemTagMapper;
    private final ContestMapper contestMapper;
    private final ContestProblemMapper contestProblemMapper;

    public PageResult<ProblemSummary> list(int page, int size, String keyword, String difficulty,
                                           String category, String subcategory, String tagName) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(100, Math.max(1, size));
        if (StringUtils.hasText(difficulty) && !DIFFICULTIES.contains(difficulty)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "难度参数不正确");
        }

        List<Long> problemIdsByTag = null;
        if (StringUtils.hasText(tagName)) {
            Tag tag = tagMapper.selectOne(new LambdaQueryWrapper<Tag>().eq(Tag::getName, tagName.trim()));
            if (tag == null) {
                return PageResult.of(List.of(), 0, safePage, safeSize);
            }
            problemIdsByTag = problemTagMapper.selectProblemIdsByTagId(tag.getId());
            if (problemIdsByTag.isEmpty()) {
                return PageResult.of(List.of(), 0, safePage, safeSize);
            }
        }

        LambdaQueryWrapper<Problem> wrapper = new LambdaQueryWrapper<Problem>()
                .eq(Problem::getStatus, "PUBLISHED")
                .eq(StringUtils.hasText(difficulty), Problem::getDifficulty, difficulty)
                .eq(StringUtils.hasText(category), Problem::getCategory, category == null ? null : category.trim())
                .eq(StringUtils.hasText(subcategory), Problem::getSubcategory, subcategory == null ? null : subcategory.trim())
                .like(StringUtils.hasText(keyword), Problem::getTitle, keyword == null ? null : keyword.trim())
                .in(problemIdsByTag != null, Problem::getId, problemIdsByTag)
                .orderByAsc(Problem::getProblemNo);

        Page<Problem> result = problemMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<Long> ids = result.getRecords().stream().map(Problem::getId).toList();
        Map<Long, List<String>> tags = loadTags(ids);

        List<ProblemSummary> items = result.getRecords().stream()
                .map(problem -> toSummary(problem, tags))
                .toList();
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    public ProblemDetail detail(Integer problemNo) {
        return detail(problemNo, null);
    }

    /**
     * 题目详情；带 contestId 时按比赛环境校验：
     * 比赛必须已发布、已开始，且题目属于该场比赛。
     */
    public ProblemDetail detail(Integer problemNo, Long contestId) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo)
                .eq(Problem::getStatus, "PUBLISHED"));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在或未发布");
        }
        if (contestId != null) {
            Contest contest = contestMapper.selectById(contestId);
            if (contest == null || !"PUBLISHED".equals(contest.getStatus())) {
                throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在或未发布");
            }
            if (contest.getStartAt() != null && contest.getStartAt().isAfter(LocalDateTime.now())) {
                throw new BizException(ErrorCode.BAD_REQUEST, "比赛尚未开始，题目将在开始后公布");
            }
            long linked = contestProblemMapper.selectCount(new LambdaQueryWrapper<ContestProblem>()
                    .eq(ContestProblem::getContestId, contestId)
                    .eq(ContestProblem::getProblemId, problem.getId()));
            if (linked == 0) {
                throw new BizException(ErrorCode.NOT_FOUND, "该题目不属于本场比赛");
            }
        }
        return toDetail(problem);
    }

    /** 相邻题目按题号排序，只考虑已发布题目。 */
    public ProblemNavigation navigation(Integer problemNo) {
        ProblemNavRow prev = problemNavMapper.selectPrev(problemNo);
        ProblemNavRow next = problemNavMapper.selectNext(problemNo);
        return new ProblemNavigation(
                prev == null ? null : prev.getProblemNo(),
                prev == null ? null : prev.getTitle(),
                next == null ? null : next.getProblemNo(),
                next == null ? null : next.getTitle());
    }

    /** 按给定 id 顺序返回题目摘要，收藏列表等场景复用。 */
    public List<ProblemSummary> summariesByIds(List<Long> problemIds) {
        if (problemIds == null || problemIds.isEmpty()) {
            return List.of();
        }
        List<Problem> problems = problemMapper.selectBatchIds(problemIds);
        if (problems.isEmpty()) {
            return List.of();
        }
        Map<Long, List<String>> tags = loadTags(problemIds);
        java.util.Map<Long, ProblemSummary> byId = problems.stream()
                .collect(java.util.stream.Collectors.toMap(Problem::getId, p -> toSummary(p, tags)));
        return problemIds.stream().map(byId::get).filter(java.util.Objects::nonNull).toList();
    }

    /**
     * 随机取一道已发布题目，筛选条件与列表一致。
     * excludeNos 为最近抽过的题号，用于避免连续抽到同一道；候选被排空时自动忽略排除列表。
     */
    public ProblemDetail random(String keyword, String difficulty, String category,
                                String subcategory, List<Integer> excludeNos) {
        if (StringUtils.hasText(difficulty) && !DIFFICULTIES.contains(difficulty)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "难度参数不正确");
        }
        Problem problem = pickRandom(keyword, difficulty, category, subcategory, excludeNos);
        if (problem == null && excludeNos != null && !excludeNos.isEmpty()) {
            problem = pickRandom(keyword, difficulty, category, subcategory, List.of());
        }
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "当前筛选下没有可抽取的题目");
        }
        return toDetail(problem);
    }

    private Problem pickRandom(String keyword, String difficulty, String category,
                               String subcategory, List<Integer> excludeNos) {
        LambdaQueryWrapper<Problem> wrapper = new LambdaQueryWrapper<Problem>()
                .eq(Problem::getStatus, "PUBLISHED")
                .eq(StringUtils.hasText(difficulty), Problem::getDifficulty, difficulty)
                .eq(StringUtils.hasText(category), Problem::getCategory, category == null ? null : category.trim())
                .eq(StringUtils.hasText(subcategory), Problem::getSubcategory, subcategory == null ? null : subcategory.trim())
                .like(StringUtils.hasText(keyword), Problem::getTitle, keyword == null ? null : keyword.trim())
                .notIn(excludeNos != null && !excludeNos.isEmpty(), Problem::getProblemNo, excludeNos);
        Long total = problemMapper.selectCount(wrapper);
        if (total == null || total == 0) {
            return null;
        }
        int offset = ThreadLocalRandom.current().nextInt(total.intValue());
        return problemMapper.selectOne(wrapper.orderByAsc(Problem::getProblemNo)
                .last("LIMIT 1 OFFSET " + offset));
    }

    public ProblemDetail daily() {        Long total = problemMapper.selectCount(new LambdaQueryWrapper<Problem>().eq(Problem::getStatus, "PUBLISHED"));
        if (total == null || total == 0) {
            throw new BizException(ErrorCode.NOT_FOUND, "题库还没有已发布题目");
        }
        int offset = (int) (LocalDate.now(ZoneOffset.UTC).getDayOfYear() % total);
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getStatus, "PUBLISHED")
                .orderByAsc(Problem::getProblemNo)
                .last("LIMIT 1 OFFSET " + offset));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题库还没有已发布题目");
        }
        return toDetail(problem);
    }

    private ProblemDetail toDetail(Problem problem) {
        List<SampleItem> samples = sampleMapper.selectList(new LambdaQueryWrapper<ProblemSample>()
                        .eq(ProblemSample::getProblemId, problem.getId())
                        .orderByAsc(ProblemSample::getSortOrder))
                .stream()
                .map(sample -> new SampleItem(sample.getInput(), sample.getOutput(), sample.getExplanation()))
                .toList();

        Map<String, String> templates = new LinkedHashMap<>();
        templateMapper.selectList(new LambdaQueryWrapper<ProblemCodeTemplate>()
                        .eq(ProblemCodeTemplate::getProblemId, problem.getId()))
                .forEach(template -> templates.put(template.getLanguage(), template.getTemplate()));

        List<String> tags = loadTags(List.of(problem.getId())).getOrDefault(problem.getId(), List.of());
        return new ProblemDetail(
                problem.getId(),
                problem.getProblemNo(),
                problem.getTitle(),
                problem.getDifficulty(),
                problem.getCategory(),
                problem.getSubcategory(),
                problem.getDescription(),
                problem.getInputFormat(),
                problem.getOutputFormat(),
                problem.getConstraints(),
                problem.getExpectedComplexity(),
                problem.getTimeLimitMs(),
                problem.getMemoryLimitMb(),
                problem.getSource(),
                problem.getSourceUrl(),
                problem.getLicense(),
                tags,
                samples,
                templates
        );
    }

    private ProblemSummary toSummary(Problem problem, Map<Long, List<String>> tags) {
        return new ProblemSummary(
                problem.getId(),
                problem.getProblemNo(),
                problem.getTitle(),
                problem.getDifficulty(),
                problem.getCategory(),
                problem.getSubcategory(),
                tags.getOrDefault(problem.getId(), List.of()),
                problem.getTimeLimitMs(),
                problem.getMemoryLimitMb(),
                problem.getSource()
        );
    }

    private Map<Long, List<String>> loadTags(List<Long> problemIds) {
        if (problemIds.isEmpty()) {
            return Map.of();
        }
        List<ProblemTagRow> rows = problemTagMapper.selectByProblemIds(problemIds);
        if (rows.isEmpty()) {
            return Map.of();
        }
        List<Long> tagIds = rows.stream().map(ProblemTagRow::getTagId).distinct().toList();
        Map<Long, String> names = new HashMap<>();
        tagMapper.selectBatchIds(tagIds).forEach(tag -> names.put(tag.getId(), tag.getName()));

        Map<Long, List<String>> result = new HashMap<>();
        for (ProblemTagRow row : rows) {
            String name = names.get(row.getTagId());
            if (name == null) {
                continue;
            }
            result.computeIfAbsent(row.getProblemId(), key -> new ArrayList<>()).add(name);
        }
        return result;
    }
}
