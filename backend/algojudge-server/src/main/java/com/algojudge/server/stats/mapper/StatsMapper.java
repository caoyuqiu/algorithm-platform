package com.algojudge.server.stats.mapper;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.time.LocalDateTime;
import java.util.List;

@Mapper
public interface StatsMapper {

    @Select("""
            <script>
            SELECT DATE_FORMAT(created_at, '%Y-%m-%d') AS day,
                   COUNT(*) AS total,
                   COALESCE(SUM(CASE WHEN status = 'ACCEPTED' THEN 1 ELSE 0 END), 0) AS accepted
            FROM submissions
            WHERE user_id = #{userId}
              AND created_at &gt;= #{since} AND created_at &lt; #{until}
            <if test="language != null">AND language = #{language}</if>
            GROUP BY day
            ORDER BY day
            </script>
            """)
    List<DailyRow> selectDaily(@Param("userId") Long userId,
                               @Param("since") LocalDateTime since,
                               @Param("until") LocalDateTime until,
                               @Param("language") String language);

    @Select("""
            <script>
            SELECT COUNT(*) AS total,
                   COALESCE(SUM(CASE WHEN status = 'ACCEPTED' THEN 1 ELSE 0 END), 0) AS accepted,
                   COUNT(DISTINCT problem_id) AS attempted,
                   COUNT(DISTINCT CASE WHEN status = 'ACCEPTED' THEN problem_id END) AS solved
            FROM submissions
            WHERE user_id = #{userId}
              AND created_at &gt;= #{since} AND created_at &lt; #{until}
            <if test="language != null">AND language = #{language}</if>
            </script>
            """)
    TotalsRow selectTotals(@Param("userId") Long userId,
                           @Param("since") LocalDateTime since,
                           @Param("until") LocalDateTime until,
                           @Param("language") String language);

    @Select("""
            <script>
            SELECT p.difficulty AS name,
                   COUNT(DISTINCT CASE WHEN s.status = 'ACCEPTED' THEN s.problem_id END) AS solved,
                   COUNT(DISTINCT s.problem_id) AS attempted
            FROM submissions s
            JOIN problems p ON p.id = s.problem_id
            WHERE s.user_id = #{userId}
              AND s.created_at &gt;= #{since} AND s.created_at &lt; #{until}
            <if test="language != null">AND s.language = #{language}</if>
            GROUP BY p.difficulty
            </script>
            """)
    List<NameCountRow> selectDifficulty(@Param("userId") Long userId,
                                        @Param("since") LocalDateTime since,
                                        @Param("until") LocalDateTime until,
                                        @Param("language") String language);

    @Select("""
            <script>
            SELECT COALESCE(p.category, '未分类') AS name,
                   COUNT(DISTINCT CASE WHEN s.status = 'ACCEPTED' THEN s.problem_id END) AS solved,
                   COUNT(DISTINCT s.problem_id) AS attempted
            FROM submissions s
            JOIN problems p ON p.id = s.problem_id
            WHERE s.user_id = #{userId}
              AND s.created_at &gt;= #{since} AND s.created_at &lt; #{until}
            <if test="language != null">AND s.language = #{language}</if>
            GROUP BY COALESCE(p.category, '未分类')
            </script>
            """)
    List<NameCountRow> selectCategory(@Param("userId") Long userId,
                                      @Param("since") LocalDateTime since,
                                      @Param("until") LocalDateTime until,
                                      @Param("language") String language);

    @Select("""
            <script>
            SELECT language AS name, COUNT(*) AS total
            FROM submissions
            WHERE user_id = #{userId}
              AND created_at &gt;= #{since} AND created_at &lt; #{until}
            <if test="language != null">AND language = #{language}</if>
            GROUP BY language
            ORDER BY total DESC, language ASC
            </script>
            """)
    List<LanguageRow> selectLanguage(@Param("userId") Long userId,
                                     @Param("since") LocalDateTime since,
                                     @Param("until") LocalDateTime until,
                                     @Param("language") String language);

    /** 语言筛选项：不受时间与语言筛选影响的全量语言列表。 */
    @Select("""
            SELECT language AS name, COUNT(*) AS total
            FROM submissions
            WHERE user_id = #{userId}
            GROUP BY language
            ORDER BY total DESC, language ASC
            """)
    List<LanguageRow> selectLanguageAll(@Param("userId") Long userId);

    @Select("SELECT COUNT(*) FROM problems WHERE status = 'PUBLISHED'")
    long countPublishedProblems();
}
