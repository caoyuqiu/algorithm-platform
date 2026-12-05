-- ============================================================
-- V2：题库导入支持
-- 1. 题目由导入脚本写入，没有后台管理员，created_by 允许为空
-- 2. 保留数据来源与许可证信息
-- ============================================================

ALTER TABLE `problems`
  MODIFY COLUMN `created_by` BIGINT UNSIGNED NULL COMMENT '创建/导入者；系统导入为空';

ALTER TABLE `problems`
  ADD COLUMN `license` VARCHAR(64) NULL COMMENT '题目内容许可证/来源说明' AFTER `source`,
  ADD COLUMN `source_url` VARCHAR(512) NULL COMMENT '原始题目链接' AFTER `license`;
