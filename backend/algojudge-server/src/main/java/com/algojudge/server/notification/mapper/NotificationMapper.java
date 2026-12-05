package com.algojudge.server.notification.mapper;

import com.algojudge.server.notification.entity.Notification;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.time.LocalDateTime;

@Mapper
public interface NotificationMapper extends BaseMapper<Notification> {

    /** 比赛发布公告：一次性写给所有正常状态用户，写库在数据库内完成。 */
    @Insert("""
            INSERT INTO notifications (user_id, type, actor_id, contest_id, title, content, link, created_at)
            SELECT id, 'CONTEST', #{actorId}, #{contestId}, #{title}, #{content}, #{link}, #{createdAt}
            FROM users
            WHERE status = 'ACTIVE' AND id <> #{actorId}
            """)
    int insertContestBroadcast(@Param("actorId") Long actorId,
                               @Param("contestId") Long contestId,
                               @Param("title") String title,
                               @Param("content") String content,
                               @Param("link") String link,
                               @Param("createdAt") LocalDateTime createdAt);

    /** 系统公告：写给所有正常状态用户。 */
    @Insert("""
            INSERT INTO notifications (user_id, type, actor_id, title, content, link, created_at)
            SELECT id, 'SYSTEM', #{actorId}, #{title}, #{content}, #{link}, #{createdAt}
            FROM users
            WHERE status = 'ACTIVE'
            """)
    int insertSystemAnnouncement(@Param("actorId") Long actorId,
                                 @Param("title") String title,
                                 @Param("content") String content,
                                 @Param("link") String link,
                                 @Param("createdAt") LocalDateTime createdAt);

    /** 开赛提醒：只发给已报名该场比赛的用户。 */
    @Insert("""
            INSERT INTO notifications (user_id, type, contest_id, title, content, link, created_at)
            SELECT user_id, 'CONTEST_REMINDER', #{contestId}, #{title}, #{content}, #{link}, #{createdAt}
            FROM contest_registrations
            WHERE contest_id = #{contestId}
            """)
    int insertContestReminder(@Param("contestId") Long contestId,
                              @Param("title") String title,
                              @Param("content") String content,
                              @Param("link") String link,
                              @Param("createdAt") LocalDateTime createdAt);
}
