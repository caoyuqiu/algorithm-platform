-- ============================================================
-- V15：消息类型扩展 - 开赛提醒
-- 系统公告复用 SYSTEM，开赛提醒使用 CONTEST_REMINDER
-- ============================================================

ALTER TABLE `notifications` DROP CHECK `chk_notifications_type`;

ALTER TABLE `notifications`
  ADD CONSTRAINT `chk_notifications_type`
  CHECK (`type` IN ('REPLY','POST_LIKE','COMMENT_LIKE','CONTEST','CONTEST_REMINDER','SYSTEM'));
