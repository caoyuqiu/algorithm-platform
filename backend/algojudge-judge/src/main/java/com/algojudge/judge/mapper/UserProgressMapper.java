package com.algojudge.judge.mapper;

import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;

import java.time.LocalDateTime;

/**
 * 判题结束后的副作用：用户-题目状态与用户统计。
 */
@Mapper
public interface UserProgressMapper {

    @Select("SELECT status FROM user_problem_status WHERE user_id = #{userId} AND problem_id = #{problemId}")
    String selectStatus(@Param("userId") Long userId, @Param("problemId") Long problemId);

    @Insert("""
            INSERT INTO user_problem_status
              (user_id, problem_id, status, first_solved_at, last_submitted_at,
               best_time_ms, best_memory_kb, best_score)
            VALUES
              (#{userId}, #{problemId}, #{status}, #{solvedAt}, NOW(3),
               #{timeMs}, #{memoryKb}, #{score})
            ON DUPLICATE KEY UPDATE
              status = IF(status = 'SOLVED', 'SOLVED', VALUES(status)),
              first_solved_at = COALESCE(first_solved_at, VALUES(first_solved_at)),
              last_submitted_at = NOW(3),
              best_time_ms = CASE
                  WHEN VALUES(best_time_ms) IS NULL THEN best_time_ms
                  WHEN best_time_ms IS NULL THEN VALUES(best_time_ms)
                  ELSE LEAST(best_time_ms, VALUES(best_time_ms)) END,
              best_memory_kb = CASE
                  WHEN VALUES(best_memory_kb) IS NULL THEN best_memory_kb
                  WHEN best_memory_kb IS NULL THEN VALUES(best_memory_kb)
                  ELSE LEAST(best_memory_kb, VALUES(best_memory_kb)) END,
              best_score = GREATEST(best_score, VALUES(best_score))
            """)
    int upsert(@Param("userId") Long userId,
               @Param("problemId") Long problemId,
               @Param("status") String status,
               @Param("solvedAt") LocalDateTime solvedAt,
               @Param("timeMs") Integer timeMs,
               @Param("memoryKb") Integer memoryKb,
               @Param("score") int score);

    @Update("UPDATE users SET solved_count = solved_count + 1 WHERE id = #{userId}")
    int incrementSolved(@Param("userId") Long userId);

    /**
     * 按差值调整 accepted_count：delta 为 +1（首次 AC）、-1（rejudge 由 AC 改判为非 AC）、
     * 0（状态未变，幂等不调整）。配合 {@link #markAcceptedCounted} 保证同一条提交无论
     * 被 rejudge 多少次都不会重复计数。
     */
    @Update("UPDATE users SET accepted_count = accepted_count + #{delta} WHERE id = #{userId}")
    int adjustAcceptedCount(@Param("userId") Long userId, @Param("delta") int delta);

    @Update("UPDATE submissions SET accepted_counted = #{counted} WHERE id = #{submissionId}")
    int markAcceptedCounted(@Param("submissionId") Long submissionId, @Param("counted") int counted);
}
