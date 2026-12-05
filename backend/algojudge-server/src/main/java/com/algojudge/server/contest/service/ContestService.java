package com.algojudge.server.contest.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.contest.dto.ContestDetail;
import com.algojudge.server.contest.dto.ContestProblemItem;
import com.algojudge.server.contest.dto.ContestRankCell;
import com.algojudge.server.contest.dto.ContestRankItem;
import com.algojudge.server.contest.dto.ContestRegisterResponse;
import com.algojudge.server.contest.dto.ContestSummary;
import com.algojudge.server.contest.dto.ContestUpsertRequest;
import com.algojudge.server.contest.entity.Contest;
import com.algojudge.server.contest.entity.ContestProblem;
import com.algojudge.server.contest.entity.ContestRegistration;
import com.algojudge.server.contest.mapper.ContestMapper;
import com.algojudge.server.contest.mapper.ContestProblemMapper;
import com.algojudge.server.contest.mapper.ContestRegistrationMapper;
import com.algojudge.server.notification.service.NotificationService;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.security.AuthUser;
import com.algojudge.server.submission.entity.Submission;
import com.algojudge.server.submission.mapper.SubmissionMapper;
import com.algojudge.server.user.entity.User;
import com.algojudge.server.user.mapper.UserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 比赛：管理员建赛/发布，用户报名与实时 ACM 罚时榜。
 * 比赛列表状态由时间计算，数据库只区分草稿与已发布。
 */
@Service
@RequiredArgsConstructor
public class ContestService {

    public static final String STATUS_DRAFT = "DRAFT";
    public static final String STATUS_PUBLISHED = "PUBLISHED";
    public static final String STATUS_UPCOMING = "UPCOMING";
    public static final String STATUS_RUNNING = "RUNNING";
    public static final String STATUS_ENDED = "ENDED";
    private static final String RULE_ACM = "ACM";
    private static final int MAX_PAGE_SIZE = 50;
    private static final int WRONG_PENALTY_MINUTES = 20;

    private static final Set<String> TERMINAL_STATUSES = Set.of(
            "ACCEPTED", "WRONG_ANSWER", "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED",
            "RUNTIME_ERROR", "COMPILE_ERROR", "OUTPUT_LIMIT_EXCEEDED", "SYSTEM_ERROR");

    private final ContestMapper contestMapper;
    private final ContestProblemMapper contestProblemMapper;
    private final ContestRegistrationMapper registrationMapper;
    private final SubmissionMapper submissionMapper;
    private final ProblemMapper problemMapper;
    private final UserMapper userMapper;
    private final NotificationService notificationService;

    /* ---------------- 用户端 ---------------- */

    public PageResult<ContestSummary> listPublic(String scope, int page, int size) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        LocalDateTime now = LocalDateTime.now();
        LambdaQueryWrapper<Contest> wrapper = new LambdaQueryWrapper<Contest>()
                .eq(Contest::getStatus, STATUS_PUBLISHED);
        switch (scope == null ? "" : scope.toLowerCase()) {
            case "upcoming" -> wrapper.gt(Contest::getStartAt, now);
            case "running" -> wrapper.le(Contest::getStartAt, now).ge(Contest::getEndAt, now);
            case "ended" -> wrapper.lt(Contest::getEndAt, now);
            default -> { }
        }
        if ("upcoming".equalsIgnoreCase(scope)) {
            wrapper.orderByAsc(Contest::getStartAt);
        } else {
            wrapper.orderByDesc(Contest::getStartAt);
        }
        Page<Contest> result = contestMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        return PageResult.of(toSummaries(result.getRecords()), result.getTotal(), safePage, safeSize);
    }

    public ContestDetail detail(Long contestId, AuthUser viewer) {
        Contest contest = requireContest(contestId);
        boolean admin = isAdmin(viewer);
        if (!STATUS_PUBLISHED.equals(contest.getStatus()) && !admin) {
            throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在");
        }
        return buildDetail(contest, viewer, admin);
    }

    @Transactional
    public ContestRegisterResponse register(Long contestId, Long userId) {
        Contest contest = requireContest(contestId);
        if (!STATUS_PUBLISHED.equals(contest.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在");
        }
        if (contest.getStartAt() != null && !LocalDateTime.now().isBefore(contest.getStartAt())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "比赛已开始，报名已截止");
        }
        boolean exists = registrationMapper.selectCount(new LambdaQueryWrapper<ContestRegistration>()
                .eq(ContestRegistration::getContestId, contestId)
                .eq(ContestRegistration::getUserId, userId)) > 0;
        if (!exists) {
            ContestRegistration registration = new ContestRegistration();
            registration.setContestId(contestId);
            registration.setUserId(userId);
            try {
                registrationMapper.insert(registration);
                contestMapper.update(null, new LambdaUpdateWrapper<Contest>()
                        .eq(Contest::getId, contestId)
                        .setSql("registered_count = registered_count + 1"));
            } catch (DuplicateKeyException ignored) {
                // 并发重复报名：视为已报名
            }
        }
        Contest latest = contestMapper.selectById(contestId);
        int count = latest == null || latest.getRegisteredCount() == null ? 0 : latest.getRegisteredCount();
        return new ContestRegisterResponse(true, count);
    }

    public List<ContestRankItem> ranking(Long contestId) {
        Contest contest = requireContest(contestId);
        if (!STATUS_PUBLISHED.equals(contest.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在");
        }
        List<ContestProblem> links = listProblemLinks(contestId);
        List<Submission> submissions = loadContestSubmissions(contestId);

        LinkedHashMap<Long, Map<Long, List<Submission>>> byUser = new LinkedHashMap<>();
        for (ContestRegistration registration : registrationMapper.selectList(
                new LambdaQueryWrapper<ContestRegistration>()
                        .eq(ContestRegistration::getContestId, contestId))) {
            byUser.putIfAbsent(registration.getUserId(), new HashMap<>());
        }
        for (Submission submission : submissions) {
            byUser.computeIfAbsent(submission.getUserId(), key -> new HashMap<>())
                    .computeIfAbsent(submission.getProblemId(), key -> new ArrayList<>())
                    .add(submission);
        }
        if (byUser.isEmpty()) {
            return List.of();
        }

        // 把比赛本地时间换算到提交记录使用的数据库时钟，保证罚时准确
        LocalDateTime dbNow = contestMapper.selectDbNow();
        Duration clockOffset = dbNow == null ? Duration.ZERO
                : Duration.between(LocalDateTime.now(), dbNow);
        LocalDateTime startDb = contest.getStartAt().plus(clockOffset);

        Map<Long, User> users = loadUsers(byUser.keySet());
        List<ContestRankItem> items = new ArrayList<>(byUser.size());
        for (Map.Entry<Long, Map<Long, List<Submission>>> entry : byUser.entrySet()) {
            User user = users.get(entry.getKey());
            List<ContestRankCell> cells = new ArrayList<>(links.size());
            int solved = 0;
            int penalty = 0;
            Integer lastAcceptedMinutes = null;
            for (ContestProblem link : links) {
                List<Submission> list = entry.getValue().get(link.getProblemId());
                CellStat stat = computeCell(list, startDb);
                cells.add(new ContestRankCell(link.getLabel(), stat.accepted(),
                        stat.wrongAttempts(), stat.acceptedMinutes()));
                if (stat.accepted()) {
                    solved++;
                    penalty += stat.acceptedMinutes() + stat.wrongAttempts() * WRONG_PENALTY_MINUTES;
                    if (lastAcceptedMinutes == null || stat.acceptedMinutes() > lastAcceptedMinutes) {
                        lastAcceptedMinutes = stat.acceptedMinutes();
                    }
                }
            }
            items.add(new ContestRankItem(0,
                    entry.getKey(),
                    user == null ? null : user.getUsername(),
                    user == null ? "未知用户" : user.getNickname(),
                    user == null ? null : user.getAvatarUrl(),
                    solved,
                    penalty,
                    lastAcceptedMinutes,
                    cells));
        }

        items.sort(Comparator
                .comparingInt(ContestRankItem::solvedCount).reversed()
                .thenComparingInt(ContestRankItem::penalty)
                .thenComparing(item -> item.lastAcceptedMinutes() == null
                        ? Integer.MAX_VALUE : item.lastAcceptedMinutes())
                .thenComparing(ContestRankItem::userId));

        List<ContestRankItem> ranked = new ArrayList<>(items.size());
        ContestRankItem previous = null;
        int rank = 0;
        for (int i = 0; i < items.size(); i++) {
            ContestRankItem item = items.get(i);
            boolean tie = previous != null
                    && previous.solvedCount() == item.solvedCount()
                    && previous.penalty() == item.penalty()
                    && java.util.Objects.equals(previous.lastAcceptedMinutes(), item.lastAcceptedMinutes());
            if (!tie) {
                rank = i + 1;
            }
            ranked.add(new ContestRankItem(rank, item.userId(), item.username(), item.nickname(),
                    item.avatarUrl(), item.solvedCount(), item.penalty(),
                    item.lastAcceptedMinutes(), item.cells()));
            previous = item;
        }
        return ranked;
    }

    /* ---------------- 管理员 ---------------- */

    public PageResult<ContestSummary> listAdmin(int page, int size) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        Page<Contest> result = contestMapper.selectPage(new Page<>(safePage, safeSize),
                new LambdaQueryWrapper<Contest>().orderByDesc(Contest::getCreatedAt));
        return PageResult.of(toSummaries(result.getRecords()), result.getTotal(), safePage, safeSize);
    }

    public ContestDetail adminDetail(Long contestId) {
        return buildDetail(requireContest(contestId), null, true);
    }

    @Transactional
    public ContestDetail create(Long adminId, ContestUpsertRequest request) {
        List<Problem> problems = validateAndLoadProblems(request);
        Contest contest = new Contest();
        contest.setTitle(request.title().trim());
        contest.setDescription(normalizeText(request.description()));
        contest.setRuleType(RULE_ACM);
        contest.setStartAt(request.startAt());
        contest.setEndAt(request.endAt());
        contest.setStatus(STATUS_DRAFT);
        contest.setRegisteredCount(0);
        contest.setCreatedBy(adminId);
        contestMapper.insert(contest);
        replaceProblems(contest.getId(), problems);
        return buildDetail(contestMapper.selectById(contest.getId()), null, true);
    }

    @Transactional
    public ContestDetail update(Long contestId, ContestUpsertRequest request) {
        Contest contest = requireContest(contestId);
        List<Problem> problems = validateAndLoadProblems(request);
        Contest update = new Contest();
        update.setId(contest.getId());
        update.setTitle(request.title().trim());
        update.setDescription(normalizeText(request.description()));
        update.setStartAt(request.startAt());
        update.setEndAt(request.endAt());
        contestMapper.updateById(update);
        replaceProblems(contestId, problems);
        return buildDetail(contestMapper.selectById(contestId), null, true);
    }

    @Transactional
    public void delete(Long contestId) {
        requireContest(contestId);
        contestProblemMapper.delete(new LambdaQueryWrapper<ContestProblem>()
                .eq(ContestProblem::getContestId, contestId));
        registrationMapper.delete(new LambdaQueryWrapper<ContestRegistration>()
                .eq(ContestRegistration::getContestId, contestId));
        contestMapper.deleteById(contestId);
    }

    public ContestSummary publish(Long contestId, boolean published, Long actorId) {
        Contest contest = requireContest(contestId);
        if (published) {
            long problemCount = contestProblemMapper.selectCount(new LambdaQueryWrapper<ContestProblem>()
                    .eq(ContestProblem::getContestId, contestId));
            if (problemCount == 0) {
                throw new BizException(ErrorCode.BAD_REQUEST, "请先为比赛添加至少一道题目");
            }
        }
        Contest update = new Contest();
        update.setId(contestId);
        update.setStatus(published ? STATUS_PUBLISHED : STATUS_DRAFT);
        contestMapper.updateById(update);
        Contest latest = contestMapper.selectById(contestId);
        if (published) {
            notificationService.contestPublished(latest, actorId);
        }
        return toSummaries(List.of(latest)).get(0);
    }

    /** 普通用户从题库选题创建比赛，创建后直接对所有用户可见。 */
    @Transactional
    public ContestDetail createByUser(Long userId, ContestUpsertRequest request) {
        if (request.startAt().isBefore(LocalDateTime.now())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "开始时间必须晚于当前时间");
        }
        List<Problem> problems = validateAndLoadProblems(request);
        Contest contest = new Contest();
        contest.setTitle(request.title().trim());
        contest.setDescription(normalizeText(request.description()));
        contest.setRuleType(RULE_ACM);
        contest.setStartAt(request.startAt());
        contest.setEndAt(request.endAt());
        contest.setStatus(STATUS_PUBLISHED);
        contest.setRegisteredCount(0);
        contest.setCreatedBy(userId);
        contestMapper.insert(contest);
        replaceProblems(contest.getId(), problems);
        Contest latest = contestMapper.selectById(contest.getId());
        notificationService.contestPublished(latest, userId);
        return buildDetail(latest, null, false);
    }

    /** 创建者或管理员删除比赛；比赛开始后只有管理员可以删除。 */
    @Transactional
    public void deleteByOwner(Long contestId, AuthUser viewer) {
        Contest contest = requireContest(contestId);
        boolean admin = isAdmin(viewer);
        if (!admin && (viewer == null || !viewer.id().equals(contest.getCreatedBy()))) {
            throw new BizException(ErrorCode.FORBIDDEN, "只能删除自己创建的比赛");
        }
        if (!admin && LocalDateTime.now().isAfter(contest.getStartAt())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "比赛已开始，无法删除");
        }
        contestProblemMapper.delete(new LambdaQueryWrapper<ContestProblem>()
                .eq(ContestProblem::getContestId, contestId));
        registrationMapper.delete(new LambdaQueryWrapper<ContestRegistration>()
                .eq(ContestRegistration::getContestId, contestId));
        contestMapper.deleteById(contestId);
    }

    /* ---------------- 内部 ---------------- */

    private ContestDetail buildDetail(Contest contest, AuthUser viewer, boolean admin) {
        String status = displayStatus(contest);
        boolean registered = viewer != null && registrationMapper.selectCount(
                new LambdaQueryWrapper<ContestRegistration>()
                        .eq(ContestRegistration::getContestId, contest.getId())
                        .eq(ContestRegistration::getUserId, viewer.id())) > 0;
        List<ContestProblem> links = listProblemLinks(contest.getId());
        List<ContestProblemItem> problems = new ArrayList<>();
        boolean reveal = admin || !STATUS_UPCOMING.equals(status);
        if (reveal && !links.isEmpty()) {
            problems = buildProblemItems(links, contest.getId(), viewer);
        }
        return new ContestDetail(
                contest.getId(),
                contest.getTitle(),
                contest.getDescription(),
                contest.getRuleType(),
                contest.getStartAt(),
                contest.getEndAt(),
                status,
                contest.getCreatedBy(),
                contest.getRegisteredCount() == null ? 0 : contest.getRegisteredCount(),
                links.size(),
                registered,
                problems);
    }

    private List<ContestProblemItem> buildProblemItems(List<ContestProblem> links, Long contestId,
                                                       AuthUser viewer) {
        Map<Long, Problem> problems = loadProblems(links.stream().map(ContestProblem::getProblemId).toList());
        Map<Long, Set<Long>> acceptedUsers = new HashMap<>();
        Map<Long, Set<Long>> triedUsers = new HashMap<>();
        for (Submission submission : loadContestSubmissions(contestId)) {
            Map<Long, Set<Long>> target = "ACCEPTED".equals(submission.getStatus())
                    ? acceptedUsers : triedUsers;
            target.computeIfAbsent(submission.getProblemId(), key -> new HashSet<>())
                    .add(submission.getUserId());
        }
        List<ContestProblemItem> items = new ArrayList<>(links.size());
        for (ContestProblem link : links) {
            Problem problem = problems.get(link.getProblemId());
            String myStatus = null;
            if (viewer != null) {
                if (acceptedUsers.getOrDefault(link.getProblemId(), Set.of()).contains(viewer.id())) {
                    myStatus = "AC";
                } else if (triedUsers.getOrDefault(link.getProblemId(), Set.of()).contains(viewer.id())) {
                    myStatus = "TRIED";
                }
            }
            items.add(new ContestProblemItem(
                    link.getLabel(),
                    problem == null ? null : problem.getProblemNo(),
                    problem == null ? null : problem.getTitle(),
                    problem == null ? null : problem.getDifficulty(),
                    acceptedUsers.getOrDefault(link.getProblemId(), Set.of()).size(),
                    myStatus));
        }
        return items;
    }

    private CellStat computeCell(List<Submission> list, LocalDateTime startDb) {
        if (list == null || list.isEmpty()) {
            return new CellStat(false, 0, null);
        }
        int wrong = 0;
        for (Submission submission : list) {
            if ("ACCEPTED".equals(submission.getStatus())) {
                long minutes = submission.getCreatedAt() == null ? 0
                        : Duration.between(startDb, submission.getCreatedAt()).toMinutes();
                return new CellStat(true, wrong, (int) Math.max(0, minutes));
            }
            wrong++;
        }
        return new CellStat(false, wrong, null);
    }

    private List<ContestSummary> toSummaries(List<Contest> contests) {
        if (contests.isEmpty()) {
            return List.of();
        }
        Map<Long, Integer> counts = new HashMap<>();
        for (ContestProblem link : contestProblemMapper.selectList(new LambdaQueryWrapper<ContestProblem>()
                .in(ContestProblem::getContestId, contests.stream().map(Contest::getId).toList()))) {
            counts.merge(link.getContestId(), 1, Integer::sum);
        }
        List<ContestSummary> items = new ArrayList<>(contests.size());
        for (Contest contest : contests) {
            items.add(new ContestSummary(
                    contest.getId(),
                    contest.getTitle(),
                    contest.getStartAt(),
                    contest.getEndAt(),
                    displayStatus(contest),
                    contest.getRuleType(),
                    contest.getRegisteredCount() == null ? 0 : contest.getRegisteredCount(),
                    counts.getOrDefault(contest.getId(), 0)));
        }
        return items;
    }

    private List<Problem> validateAndLoadProblems(ContestUpsertRequest request) {
        if (request.endAt() == null || request.startAt() == null
                || !request.endAt().isAfter(request.startAt())) {
            throw new BizException(ErrorCode.BAD_REQUEST, "结束时间必须晚于开始时间");
        }
        List<Integer> problemNos = request.problemNos() == null ? List.of() : request.problemNos();
        Set<Integer> distinct = new LinkedHashSet<>(problemNos);
        if (distinct.isEmpty()) {
            throw new BizException(ErrorCode.BAD_REQUEST, "请至少选择一道题目");
        }
        List<Problem> problems = new ArrayList<>(distinct.size());
        for (Integer problemNo : distinct) {
            Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                    .eq(Problem::getProblemNo, problemNo)
                    .eq(Problem::getStatus, STATUS_PUBLISHED));
            if (problem == null) {
                throw new BizException(ErrorCode.BAD_REQUEST, "题目 " + problemNo + " 不存在或未发布");
            }
            problems.add(problem);
        }
        return problems;
    }

    private void replaceProblems(Long contestId, List<Problem> problems) {
        contestProblemMapper.delete(new LambdaQueryWrapper<ContestProblem>()
                .eq(ContestProblem::getContestId, contestId));
        for (int i = 0; i < problems.size(); i++) {
            ContestProblem link = new ContestProblem();
            link.setContestId(contestId);
            link.setProblemId(problems.get(i).getId());
            link.setLabel(labelFor(i));
            link.setSortOrder(i);
            contestProblemMapper.insert(link);
        }
    }

    private List<ContestProblem> listProblemLinks(Long contestId) {
        return contestProblemMapper.selectList(new LambdaQueryWrapper<ContestProblem>()
                .eq(ContestProblem::getContestId, contestId)
                .orderByAsc(ContestProblem::getSortOrder)
                .orderByAsc(ContestProblem::getId));
    }

    private List<Submission> loadContestSubmissions(Long contestId) {
        return submissionMapper.selectList(new LambdaQueryWrapper<Submission>()
                .eq(Submission::getContestId, contestId)
                .in(Submission::getStatus, TERMINAL_STATUSES)
                .orderByAsc(Submission::getCreatedAt)
                .orderByAsc(Submission::getId));
    }

    private Map<Long, Problem> loadProblems(List<Long> problemIds) {
        Map<Long, Problem> map = new HashMap<>();
        if (problemIds.isEmpty()) {
            return map;
        }
        for (Problem problem : problemMapper.selectBatchIds(new LinkedHashSet<>(problemIds))) {
            map.put(problem.getId(), problem);
        }
        return map;
    }

    private Map<Long, User> loadUsers(Set<Long> userIds) {
        Map<Long, User> map = new HashMap<>();
        if (userIds.isEmpty()) {
            return map;
        }
        for (User user : userMapper.selectBatchIds(userIds)) {
            map.put(user.getId(), user);
        }
        return map;
    }

    private Contest requireContest(Long contestId) {
        Contest contest = contestMapper.selectById(contestId);
        if (contest == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "比赛不存在");
        }
        return contest;
    }

    public String displayStatus(Contest contest) {
        if (!STATUS_PUBLISHED.equals(contest.getStatus())) {
            return STATUS_DRAFT;
        }
        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(contest.getStartAt())) {
            return STATUS_UPCOMING;
        }
        if (now.isAfter(contest.getEndAt())) {
            return STATUS_ENDED;
        }
        return STATUS_RUNNING;
    }

    private static boolean isAdmin(AuthUser viewer) {
        return viewer != null && "ADMIN".equals(viewer.role());
    }

    private static String normalizeText(String text) {
        if (!StringUtils.hasText(text)) {
            return null;
        }
        return text.trim();
    }

    private static String labelFor(int index) {
        if (index < 26) {
            return String.valueOf((char) ('A' + index));
        }
        return "A" + (index - 25);
    }

    private record CellStat(boolean accepted, int wrongAttempts, Integer acceptedMinutes) {
    }
}
