-- ============================================================
-- V3：APPS 的部分样例输入超过 TEXT(64KB)，改为 LONGTEXT
-- ============================================================

ALTER TABLE `problem_samples`
  MODIFY COLUMN `input` LONGTEXT NOT NULL,
  MODIFY COLUMN `output` LONGTEXT NOT NULL,
  MODIFY COLUMN `explanation` LONGTEXT NULL;
