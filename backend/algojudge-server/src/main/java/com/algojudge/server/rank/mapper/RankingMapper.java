package com.algojudge.server.rank.mapper;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.time.LocalDateTime;
import java.util.List;

@Mapper
public interface RankingMapper {

    @Select("""
            SELECT id AS userId, username, nickname, avatar_url AS avatarUrl,
                   solved_count AS solvedCount, accepted_count AS acceptedCount,
                   submit_count AS submitCount
            FROM users
            WHERE status = 'ACTIVE'
            ORDER BY solved_count DESC, accepted_count DESC, id ASC
            LIMIT #{limit} OFFSET #{offset}
            """)
    List<RankingRow> selectTotal(@Param("limit") int limit, @Param("offset") int offset);

    @Select("SELECT COUNT(*) FROM users WHERE status = 'ACTIVE'")
    long countTotal();

    @Select("""
            SELECT user_id AS userId,
                   COUNT(DISTINCT problem_id) AS solvedCount,
                   COUNT(*) AS acceptedCount
            FROM submissions
            WHERE status = 'ACCEPTED' AND created_at >= #{since}
            GROUP BY user_id
            ORDER BY solvedCount DESC, acceptedCount DESC, userId ASC
            LIMIT #{limit} OFFSET #{offset}
            """)
    List<RankingRow> selectWeekly(@Param("since") LocalDateTime since,
                                  @Param("limit") int limit, @Param("offset") int offset);

    @Select("""
            SELECT COUNT(DISTINCT user_id) FROM submissions
            WHERE status = 'ACCEPTED' AND created_at >= #{since}
            """)
    long countWeekly(@Param("since") LocalDateTime since);

    @Select("""
            <script>
            SELECT id AS userId, username, nickname, avatar_url AS avatarUrl,
                   solved_count AS solvedCount, accepted_count AS acceptedCount,
                   submit_count AS submitCount
            FROM users WHERE id IN
            <foreach collection="ids" item="id" open="(" separator="," close=")">#{id}</foreach>
            </script>
            """)
    List<RankingRow> selectByIds(@Param("ids") List<Long> ids);
}
