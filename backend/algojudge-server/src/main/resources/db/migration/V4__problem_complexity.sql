-- ============================================================
-- V4：题目期望时间复杂度（展示用，不作为自动判题依据）
-- ============================================================

ALTER TABLE `problems`
  ADD COLUMN `expected_complexity` VARCHAR(32) NULL
    COMMENT '期望时间复杂度，如 O(n log n)' AFTER `constraints`;
