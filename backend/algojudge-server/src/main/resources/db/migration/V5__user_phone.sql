-- ============================================================
-- V5：手机号注册与登录
-- ============================================================

ALTER TABLE `users`
  ADD COLUMN `phone` VARCHAR(20) NULL COMMENT '手机号，注册必填，唯一' AFTER `username`,
  ADD UNIQUE KEY `uk_users_phone` (`phone`);
