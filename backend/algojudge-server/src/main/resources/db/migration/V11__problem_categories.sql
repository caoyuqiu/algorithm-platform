-- ============================================================
-- V11：题库两级分类
-- 1. problems 增加 category / subcategory 冗余字段，便于筛选
-- 2. problem_categories 维护两级分类树与展示顺序
-- ============================================================

ALTER TABLE `problems`
  ADD COLUMN `category`    VARCHAR(64) NULL COMMENT '一级分类' AFTER `difficulty`,
  ADD COLUMN `subcategory` VARCHAR(64) NULL COMMENT '二级分类' AFTER `category`,
  ADD KEY `idx_problems_category` (`category`, `subcategory`);

CREATE TABLE `problem_categories` (
  `id`         BIGINT UNSIGNED NOT NULL,
  `name`       VARCHAR(64) NOT NULL COMMENT '分类名称',
  `parent_id`  BIGINT UNSIGNED NULL COMMENT '父分类，NULL 表示一级分类',
  `sort_order` INT NOT NULL DEFAULT 0 COMMENT '同层展示顺序',
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_problem_categories_parent_name` (`parent_id`, `name`),
  KEY `idx_problem_categories_parent` (`parent_id`, `sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题目分类（两级）';

-- 一级分类
INSERT INTO `problem_categories` (`id`, `name`, `parent_id`, `sort_order`) VALUES
  (1, '程序设计入门', NULL, 10),
  (2, '基础算法', NULL, 20),
  (3, '数据结构', NULL, 30),
  (4, '数学', NULL, 40),
  (5, '搜索算法', NULL, 50),
  (6, '动态规划', NULL, 60),
  (7, '字符串算法', NULL, 70);

-- 二级分类
INSERT INTO `problem_categories` (`id`, `name`, `parent_id`, `sort_order`) VALUES
  (101, '输入和输出', 1, 1),
  (102, '变量与运算', 1, 2),
  (103, '条件分支', 1, 3),
  (104, '循环结构', 1, 4),
  (105, '数组', 1, 5),
  (106, '字符串', 1, 6),
  (107, '函数与递归', 1, 7),
  (108, '打印图形', 1, 8),
  (201, '枚举', 2, 1),
  (202, '模拟', 2, 2),
  (203, '排序', 2, 3),
  (204, '二分查找', 2, 4),
  (205, '贪心', 2, 5),
  (206, '递推', 2, 6),
  (207, '前缀和与差分', 2, 7),
  (301, '栈与队列', 3, 1),
  (302, '哈希表', 3, 2),
  (303, '链表', 3, 3),
  (304, '二叉树', 3, 4),
  (401, '数论', 4, 1),
  (402, '进制与位运算', 4, 2),
  (403, '组合数学', 4, 3),
  (501, '深度优先搜索', 5, 1),
  (502, '广度优先搜索', 5, 2),
  (601, '线性动态规划', 6, 1),
  (602, '背包问题', 6, 2),
  (701, '字符串处理', 7, 1),
  (702, '字符串匹配', 7, 2);

-- 演示题目归类
UPDATE `problems` SET `category` = '程序设计入门', `subcategory` = '变量与运算' WHERE `problem_no` IN (1001, 1008, 1009);
UPDATE `problems` SET `category` = '程序设计入门', `subcategory` = '条件分支'   WHERE `problem_no` IN (1002, 1005, 1007);
UPDATE `problems` SET `category` = '程序设计入门', `subcategory` = '字符串'     WHERE `problem_no` IN (1003, 1004, 1006);
UPDATE `problems` SET `category` = '数学',       `subcategory` = '进制与位运算' WHERE `problem_no` = 1010;
