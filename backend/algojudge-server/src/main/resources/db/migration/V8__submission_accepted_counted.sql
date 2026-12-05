-- ============================================================
-- V8：rejudge 幂等保护
-- 为 submissions 增加 accepted_counted 记账标记，记录该提交是否已计入
-- users.accepted_count。判题时按「本次是否 AC - 上次是否已计入」的差值
-- 调整 accepted_count，使同一条提交无论被 rejudge 多少次都不会重复计数，
-- 且 AC <-> 非 AC 翻转时能正确 ±1。
-- 该字段只允许判题机（JudgeService）写入，rejudge 重置状态时不得清零。
-- ============================================================

ALTER TABLE `submissions`
  ADD COLUMN `accepted_counted` TINYINT NOT NULL DEFAULT 0
  COMMENT '是否已计入 users.accepted_count（0/1，rejudge 幂等保护）'
  AFTER `score`;

-- 回填历史数据：当前已是 ACCEPTED 的提交视为已计入，避免未来首次 rejudge 时重复 +1
UPDATE `submissions` SET `accepted_counted` = 1 WHERE `status` = 'ACCEPTED';
