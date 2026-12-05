-- ============================================================
-- V6：本地演示账号（手机号 13800138000 / 密码 demo1234）
-- 仅用于开发和答辩演示，正式部署前应移除或改密。
-- ============================================================

INSERT INTO `users`
  (`username`, `phone`, `email`, `password_hash`, `nickname`, `role`, `status`,
   `solved_count`, `submit_count`, `accepted_count`, `last_login_at`)
SELECT
  'demo', '13800138000', 'demo@example.com',
  '$2a$10$8VFX84E8bs4kUtlD1nR50eYT78f3gr2ytHHPjk9x8heeg0wnh7Fea',
  '演示用户', 'USER', 'ACTIVE', 0, 0, 0, NOW(3)
FROM DUAL
WHERE NOT EXISTS (
  SELECT 1 FROM `users` WHERE `phone` = '13800138000' OR `username` = 'demo'
);
