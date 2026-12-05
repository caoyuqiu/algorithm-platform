-- ============================================================
-- V7：判题规则（见 docs/05-判题机设计.md）
-- 1. 题目增加判分模式、比较器类型、浮点误差
-- 2. 删除旧的 judge_mode，由 checker_type 取代
-- 3. 逐点结果增加点序号与得分，并允许 SKIPPED
-- 4. 用户题目状态增加 OI 最高分
-- ============================================================

ALTER TABLE `problems`
  ADD COLUMN `scoring_mode` VARCHAR(8)  NOT NULL DEFAULT 'ACM' COMMENT 'ACM/OI' AFTER `memory_limit_mb`,
  ADD COLUMN `checker_type` VARCHAR(12) NOT NULL DEFAULT 'TOKEN' COMMENT 'TOKEN/FLOAT/SPJ' AFTER `scoring_mode`,
  ADD COLUMN `float_eps`    DECIMAL(12,10) NOT NULL DEFAULT 0.0000010000 COMMENT 'FLOAT 比较误差' AFTER `checker_type`;

ALTER TABLE `problems`
  ADD CONSTRAINT `chk_problems_scoring` CHECK (`scoring_mode` IN ('ACM','OI')),
  ADD CONSTRAINT `chk_problems_checker` CHECK (`checker_type` IN ('TOKEN','FLOAT','SPJ'));

-- 旧字段语义已被 checker_type 完全覆盖
ALTER TABLE `problems`
  DROP COLUMN `judge_mode`;

ALTER TABLE `submissions`
  DROP CHECK `chk_submissions_status`;

ALTER TABLE `submissions`
  ADD CONSTRAINT `chk_submissions_status` CHECK (`status` IN (
    'PENDING','QUEUED','JUDGING','ACCEPTED','PARTIAL','WRONG_ANSWER','TIME_LIMIT_EXCEEDED',
    'MEMORY_LIMIT_EXCEEDED','RUNTIME_ERROR','COMPILE_ERROR','OUTPUT_LIMIT_EXCEEDED','SYSTEM_ERROR'
  ));

ALTER TABLE `submission_case_results`
  ADD COLUMN `case_no` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '第几个测试点，从 1 开始' AFTER `testcase_id`,
  ADD COLUMN `score`   INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '该点得分（OI 模式）' AFTER `memory_used_kb`;

ALTER TABLE `submission_case_results`
  DROP CHECK `chk_case_results_status`;

-- SKIPPED：ACM 模式遇错即停后，未运行的测试点
ALTER TABLE `submission_case_results`
  ADD CONSTRAINT `chk_case_results_status` CHECK (`status` IN (
    'ACCEPTED','SKIPPED','WRONG_ANSWER','TIME_LIMIT_EXCEEDED','MEMORY_LIMIT_EXCEEDED',
    'RUNTIME_ERROR','OUTPUT_LIMIT_EXCEEDED','SYSTEM_ERROR'
  ));

ALTER TABLE `user_problem_status`
  ADD COLUMN `best_score` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'OI 模式最高得分' AFTER `best_memory_kb`;
