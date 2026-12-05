-- ============================================================
-- V10：个人中心 - 扩展用户资料字段
-- ============================================================

ALTER TABLE `users`
  ADD COLUMN `bio`      VARCHAR(200) DEFAULT NULL COMMENT '个人简介' AFTER `avatar_url`,
  ADD COLUMN `location` VARCHAR(100) DEFAULT NULL COMMENT '位置（城市/地区）' AFTER `bio`,
  ADD COLUMN `school`   VARCHAR(100) DEFAULT NULL COMMENT '学校/公司' AFTER `location`,
  ADD COLUMN `website`  VARCHAR(255) DEFAULT NULL COMMENT '个人网站' AFTER `school`;
