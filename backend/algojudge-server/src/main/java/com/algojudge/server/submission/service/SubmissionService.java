package com.algojudge.server.submission.service;

import com.algojudge.common.enums.Language;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.contest.entity.Contest;
import com.algojudge.server.contest.entity.ContestProblem;
import com.algojudge.server.contest.entity.ContestRegistration;
import com.algojudge.server.contest.mapper.ContestMapper;
import com.algojudge.server.contest.mapper.ContestProblemMapper;
import com.algojudge.server.contest.mapper.ContestRegistrationMapper;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.submission.dto.CreateSubmissionRequest;
import com.algojudge.server.submission.dto.SubmissionCaseResponse;
import com.algojudge.server.submission.dto.SubmissionResponse;
import com.algojudge.server.submission.dto.SubmissionSummary;
import com.algojudge.server.submission.entity.Submission;
import com.algojudge.server.submission.entity.SubmissionCaseResult;
import com.algojudge.server.submission.mapper.SubmissionCaseResultMapper;
import com.algojudge.server.submission.mapper.SubmissionMapper;
import com.algojudge.server.user.mapper.UserMapper;
import com.algojudge.common.api.PageResult;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.util.StringUtils;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.connection.stream.MapRecord;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SubmissionService {

    private final SubmissionMapper submissionMapper;
    private final SubmissionCaseResultMapper caseResultMapper;
    private final ProblemMapper problemMapper;
    private final UserMapper userMapper;
    private final ContestMapper contestMapper;
    private final ContestProblemMapper contestProblemMapper;
    private final ContestRegistrationMapper contestRegistrationMapper;
    private final StringRedisTemplate redisTemplate;

    @Value("${algojudge.judge.queue-key:judge:submissions}")
    private String queueKey;

    @Value("${algojudge.judge.submit-cooldown-seconds:5}")
    private long cooldownSeconds;

    public SubmissionResponse create(Long userId, CreateSubmissionRequest request) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, request.problemNo())
                .eq(Problem::getStatus, "PUBLISHED"));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在或未发布");
        }

        Long contestId = validateContest(request.contestId(), problem.getId(), userId);

        String cooldownKey = "submit:cooldown:" + userId;
        Boolean allowed = redisTemplate.opsForValue()
                .setIfAbsent(cooldownKey, "1", Duration.ofSeconds(cooldownSeconds));
        if (Boolean.FALSE.equals(allowed)) {
            throw new BizException(ErrorCode.TOO_MANY_REQUESTS, "提交过于频繁，请 " + cooldownSeconds + " 秒后再试");
        }

        Submission submission = new Submission();
        submission.setUserId(userId);
        submission.setProblemId(problem.getId());
        submission.setContestId(contestId);
        submission.setLanguage(Language.fromCode(request.language()).getCode());
        submission.setSourceCode(request.sourceCode());
        submission.setStatus("PENDING");
        submission.setScore(0);
        submissionMapper.insert(submission);
        userMapper.incrementSubmitCount(userId);

        try {
            redisTemplate.opsForStream().add(MapRecord.create(queueKey, Map.of(
                    "submissionId", String.valueOf(submission.getId()),
                    "enqueuedAt", String.valueOf(Instant.now().toEpochMilli())
            )));
        } catch (Exception ex) {
            Submission failed = new Submission();
            failed.setId(submission.getId());
            failed.setStatus("SYSTEM_ERROR");
            failed.setErrorMessage("提交入队失败");
            submissionMapper.updateById(failed);
            throw new BizException(ErrorCode.INTERNAL_ERROR, "判题队列不可用，请稍后再试");
        }

        Submission queued = new Submission();
        queued.setId(submission.getId());
        queued.setStatus("QUEUED");
        submissionMapper.updateById(queued);
        submission.setStatus("QUEUED");

        return toResponse(submission, problem);
    }

    public List<SubmissionSummary> listByProblem(Long userId, Integer problemNo) {
        return listByProblem(userId, problemNo, null);
    }

    /** 题目提交记录；传 contestId 时只返回该场比赛的提交。 */
    public List<SubmissionSummary> listByProblem(Long userId, Integer problemNo, Long contestId) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo));
        if (problem == null) {
            return List.of();
        }
        return submissionMapper.selectList(new LambdaQueryWrapper<Submission>()
                        .eq(Submission::getUserId, userId)
                        .eq(Submission::getProblemId, problem.getId())
                        .eq(contestId != null, Submission::getContestId, contestId)
                        .orderByDesc(Submission::getCreatedAt)
                        .last("LIMIT 20"))
                .stream()
                .map(item -> new SubmissionSummary(
                        item.getId(),
                        problem.getProblemNo(),
                        problem.getTitle(),
                        item.getStatus(),
                        item.getLanguage(),
                        item.getScore(),
                        item.getTimeUsedMs(),
                        item.getMemoryUsedKb(),
                        item.getCreatedAt(),
                        item.getContestId()))
                .toList();
    }

    /** 个人中心：当前用户的全量提交，分页，可按状态/题号筛选。 */
    public PageResult<SubmissionSummary> listMine(Long userId, int page, int size,
                                                  String status, Integer problemNo) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(100, Math.max(1, size));
        LambdaQueryWrapper<Submission> wrapper = new LambdaQueryWrapper<Submission>()
                .eq(Submission::getUserId, userId)
                .eq(StringUtils.hasText(status), Submission::getStatus, status)
                .orderByDesc(Submission::getCreatedAt);
        if (problemNo != null) {
            Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                    .eq(Problem::getProblemNo, problemNo));
            if (problem == null) {
                return PageResult.of(List.of(), 0, safePage, safeSize);
            }
            wrapper.eq(Submission::getProblemId, problem.getId());
        }
        Page<Submission> result = submissionMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<Submission> records = result.getRecords();
        Map<Long, Problem> problemMap = loadProblems(
                records.stream().map(Submission::getProblemId).distinct().toList());
        List<SubmissionSummary> items = records.stream()
                .map(item -> {
                    Problem p = problemMap.get(item.getProblemId());
                    return new SubmissionSummary(
                            item.getId(),
                            p == null ? null : p.getProblemNo(),
                            p == null ? null : p.getTitle(),
                            item.getStatus(),
                            item.getLanguage(),
                            item.getScore(),
                            item.getTimeUsedMs(),
                            item.getMemoryUsedKb(),
                            item.getCreatedAt(),
                            item.getContestId());
                })
                .toList();
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    private Map<Long, Problem> loadProblems(List<Long> problemIds) {
        if (problemIds.isEmpty()) {
            return Map.of();
        }
        return problemMapper.selectBatchIds(problemIds).stream()
                .collect(Collectors.toMap(Problem::getId, p -> p));
    }

    /** 比赛提交校验：比赛进行中、已报名、题目属于本场比赛。 */
    private Long validateContest(Long contestId, Long problemId, Long userId) {
        if (contestId == null) {
            return null;
        }
        Contest contest = contestMapper.selectById(contestId);
        if (contest == null || !"PUBLISHED".equals(contest.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在");
        }
        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(contest.getStartAt())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "比赛尚未开始");
        }
        if (now.isAfter(contest.getEndAt())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "比赛已结束");
        }
        boolean registered = contestRegistrationMapper.selectCount(
                new LambdaQueryWrapper<ContestRegistration>()
                        .eq(ContestRegistration::getContestId, contestId)
                        .eq(ContestRegistration::getUserId, userId)) > 0;
        if (!registered) {
            throw new BizException(ErrorCode.FORBIDDEN, "请先报名本场比赛");
        }
        boolean belongs = contestProblemMapper.selectCount(new LambdaQueryWrapper<ContestProblem>()
                .eq(ContestProblem::getContestId, contestId)
                .eq(ContestProblem::getProblemId, problemId)) > 0;
        if (!belongs) {
            throw new BizException(ErrorCode.BAD_REQUEST, "该题目不在本场比赛中");
        }
        return contestId;
    }

    public SubmissionResponse get(Long userId, Long id) {
        Submission submission = submissionMapper.selectById(id);
        if (submission == null || !submission.getUserId().equals(userId)) {
            throw new BizException(ErrorCode.NOT_FOUND, "提交记录不存在");
        }
        Problem problem = problemMapper.selectById(submission.getProblemId());
        return toResponse(submission, problem);
    }

    private SubmissionResponse toResponse(Submission submission, Problem problem) {
        List<SubmissionCaseResult> resultRows = caseResultMapper.selectList(
                new LambdaQueryWrapper<SubmissionCaseResult>()
                        .eq(SubmissionCaseResult::getSubmissionId, submission.getId())
                        .orderByAsc(SubmissionCaseResult::getId));
        List<SubmissionCaseResponse> cases = new ArrayList<>();
        for (int i = 0; i < resultRows.size(); i++) {
            SubmissionCaseResult result = resultRows.get(i);
            int caseNo = result.getCaseNo() == null || result.getCaseNo() <= 0 ? i + 1 : result.getCaseNo();
            cases.add(new SubmissionCaseResponse(
                    caseNo,
                    result.getStatus(),
                    result.getTimeUsedMs(),
                    result.getMemoryUsedKb(),
                    result.getMessage()));
        }

        return new SubmissionResponse(
                submission.getId(),
                problem == null ? null : problem.getProblemNo(),
                problem == null ? null : problem.getTitle(),
                submission.getLanguage(),
                submission.getStatus(),
                submission.getScore(),
                submission.getTimeUsedMs(),
                submission.getMemoryUsedKb(),
                submission.getCompileMessage(),
                submission.getSourceCode(),
                submission.getCreatedAt(),
                submission.getContestId(),
                cases
        );
    }
}
