/*
健康数据看板表 - 用于健康数据看板界面展示的独立表
包含所有健康指标和统计数据，无需关联其他表
支持：监测老人总数、健康指数、异常预警、用药依从性、健康状况分布等
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for tb_health_dashboard
-- ----------------------------
DROP TABLE IF EXISTS `tb_health_dashboard`;
CREATE TABLE `tb_health_dashboard`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID，自增',
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `user_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户名',
  `age` int NOT NULL COMMENT '年龄',
  `gender` tinyint NOT NULL COMMENT '性别：1-男，2-女',
  `record_date` date NOT NULL COMMENT '记录日期',
  `record_time` time NOT NULL COMMENT '记录时间',
  
  -- 核心健康指标
  `heart_rate` int NOT NULL COMMENT '心率（次/分钟）',
  `systolic_bp` int NOT NULL COMMENT '收缩压（mmHg）',
  `diastolic_bp` int NOT NULL COMMENT '舒张压（mmHg）',
  `blood_sugar` decimal(5, 2) NOT NULL COMMENT '血糖（mmol/L）',
  `body_temperature` decimal(3, 1) NOT NULL COMMENT '体温（°C）',
  `oxygen_saturation` int NOT NULL COMMENT '血氧饱和度（%）',
  `respiration_rate` int NOT NULL COMMENT '呼吸频率（次/分钟）',
  `sleep_duration` decimal(3, 1) NOT NULL COMMENT '睡眠时长（小时）',
  `sleep_quality` tinyint NOT NULL COMMENT '睡眠质量：1-差，2-一般，3-良好',
  `activity_level` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '活动水平：轻度/中度/重度',
  
  -- 异常预警相关
  `is_heart_rate_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '心率是否异常：0-正常，1-异常',
  `is_blood_pressure_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '血压是否异常：0-正常，1-异常',
  `is_blood_sugar_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '血糖是否异常：0-正常，1-异常',
  `is_temperature_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '体温是否异常：0-正常，1-异常',
  `is_oxygen_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '血氧是否异常：0-正常，1-异常',
  `abnormal_count` int NOT NULL DEFAULT 0 COMMENT '当日异常指标总数',
  
  -- 用药依从性相关
  `total_medicine_count` int NOT NULL COMMENT '当日应服药物总数',
  `taken_medicine_count` int NOT NULL COMMENT '当日已服药物总数',
  `medicine_adherence` decimal(5, 2) NOT NULL COMMENT '用药依从性（%）',
  `is_medicine_abnormal` tinyint NOT NULL DEFAULT 0 COMMENT '用药是否异常：0-正常，1-异常',
  
  -- 健康状况相关
  `health_score` decimal(5, 2) NOT NULL COMMENT '健康指数（0-100）',
  `health_status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '健康状况：良好/一般/较差/异常',
  `risk_level` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '风险等级：低风险/中风险/高风险',
  
  -- 设备相关
  `device_id` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '设备ID',
  `is_online` tinyint NOT NULL DEFAULT 1 COMMENT '设备是否在线：0-离线，1-在线',
  
  -- 时间戳
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_date`(`user_id` ASC, `record_date` ASC) USING BTREE COMMENT '用户和日期索引，提升查询效率',
  INDEX `idx_record_date`(`record_date` ASC) USING BTREE COMMENT '记录日期索引，方便按日期统计',
  INDEX `idx_health_status`(`health_status` ASC) USING BTREE COMMENT '健康状况索引，方便统计分布',
  INDEX `idx_risk_level`(`risk_level` ASC) USING BTREE COMMENT '风险等级索引，方便统计分布'
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '健康数据看板表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_health_dashboard - 虚假数据
-- ----------------------------
INSERT INTO `tb_health_dashboard` VALUES (1, 1001, '***', 75, 1, '2026-03-06', '08:00:00', 72, 125, 85, 5.8, 36.5, 98, 16, 7.5, 2, '中度', 0, 0, 0, 0, 0, 0, 3, 3, 100.00, 0, 85.50, '良好', '低风险', 'DEV_001', 1, '2026-03-06 08:00:00', '2026-03-06 08:00:00');
INSERT INTO `tb_health_dashboard` VALUES (2, 1002, '***', 82, 2, '2026-03-06', '08:30:00', 85, 140, 95, 7.2, 36.9, 93, 18, 6.5, 1, '重度', 1, 1, 1, 0, 1, 4, 4, 3, 75.00, 1, 72.80, '较差', '高风险', 'DEV_002', 1, '2026-03-06 08:30:00', '2026-03-06 08:30:00');
INSERT INTO `tb_health_dashboard` VALUES (3, 1003, '***', 68, 1, '2026-03-06', '09:00:00', 68, 118, 78, 5.5, 36.3, 99, 15, 8.5, 3, '轻度', 0, 0, 0, 0, 0, 0, 2, 2, 100.00, 0, 92.30, '良好', '低风险', 'DEV_003', 1, '2026-03-06 09:00:00', '2026-03-06 09:00:00');
INSERT INTO `tb_health_dashboard` VALUES (4, 1004, '***', 78, 2, '2026-03-06', '09:30:00', 78, 132, 88, 6.8, 36.7, 96, 17, 7.2, 2, '中度', 0, 1, 1, 0, 0, 2, 5, 4, 80.00, 0, 79.60, '一般', '中风险', 'DEV_004', 1, '2026-03-06 09:30:00', '2026-03-06 09:30:00');
INSERT INTO `tb_health_dashboard` VALUES (5, 1005, '***', 85, 1, '2026-03-06', '10:00:00', 92, 145, 98, 7.5, 37.1, 91, 20, 6.0, 1, '重度', 1, 1, 1, 1, 1, 5, 6, 4, 66.67, 1, 65.20, '异常', '高风险', 'DEV_005', 0, '2026-03-06 10:00:00', '2026-03-06 10:00:00');
INSERT INTO `tb_health_dashboard` VALUES (6, 1006, '***', 71, 2, '2026-03-06', '10:30:00', 70, 120, 80, 5.7, 36.4, 98, 16, 8.0, 3, '中度', 0, 0, 0, 0, 0, 0, 3, 3, 100.00, 0, 88.90, '良好', '低风险', 'DEV_006', 1, '2026-03-06 10:30:00', '2026-03-06 10:30:00');
INSERT INTO `tb_health_dashboard` VALUES (7, 1007, '***', 76, 1, '2026-03-06', '11:00:00', 82, 138, 92, 6.9, 36.8, 94, 19, 7.0, 2, '中度', 1, 1, 1, 0, 0, 3, 4, 3, 75.00, 1, 75.40, '较差', '中风险', 'DEV_007', 1, '2026-03-06 11:00:00', '2026-03-06 11:00:00');
INSERT INTO `tb_health_dashboard` VALUES (8, 1008, '***', 73, 2, '2026-03-06', '11:30:00', 74, 126, 84, 6.2, 36.5, 97, 17, 7.8, 3, '轻度', 0, 0, 0, 0, 0, 0, 2, 2, 100.00, 0, 86.70, '良好', '低风险', 'DEV_008', 1, '2026-03-06 11:30:00', '2026-03-06 11:30:00');
INSERT INTO `tb_health_dashboard` VALUES (9, 1009, '***', 80, 1, '2026-03-06', '12:00:00', 88, 142, 96, 7.1, 37.0, 92, 20, 6.8, 1, '重度', 1, 1, 1, 0, 1, 4, 5, 4, 80.00, 0, 71.30, '较差', '高风险', 'DEV_009', 1, '2026-03-06 12:00:00', '2026-03-06 12:00:00');
INSERT INTO `tb_health_dashboard` VALUES (10, 1010, '***', 70, 2, '2026-03-06', '12:30:00', 65, 115, 76, 5.3, 36.2, 99, 14, 8.7, 3, '轻度', 0, 0, 0, 0, 0, 0, 1, 1, 100.00, 0, 94.10, '良好', '低风险', 'DEV_010', 1, '2026-03-06 12:30:00', '2026-03-06 12:30:00');

-- 昨天的历史数据
INSERT INTO `tb_health_dashboard` VALUES (11, 1001, '***', 75, 1, '2026-03-05', '08:00:00', 74, 126, 84, 6.0, 36.5, 97, 16, 7.8, 3, '中度', 0, 0, 0, 0, 0, 0, 3, 3, 100.00, 0, 87.20, '良好', '低风险', 'DEV_001', 1, '2026-03-05 08:00:00', '2026-03-05 08:00:00');
INSERT INTO `tb_health_dashboard` VALUES (12, 1002, '***', 82, 2, '2026-03-05', '08:30:00', 83, 139, 93, 7.1, 36.8, 94, 19, 6.7, 1, '重度', 1, 1, 1, 0, 0, 3, 4, 3, 75.00, 1, 73.50, '较差', '中风险', 'DEV_002', 1, '2026-03-05 08:30:00', '2026-03-05 08:30:00');
INSERT INTO `tb_health_dashboard` VALUES (13, 1003, '***', 68, 1, '2026-03-05', '09:00:00', 67, 119, 79, 5.4, 36.3, 98, 15, 8.6, 3, '轻度', 0, 0, 0, 0, 0, 0, 2, 2, 100.00, 0, 91.50, '良好', '低风险', 'DEV_003', 1, '2026-03-05 09:00:00', '2026-03-05 09:00:00');
INSERT INTO `tb_health_dashboard` VALUES (14, 1004, '***', 78, 2, '2026-03-05', '09:30:00', 80, 135, 90, 6.9, 36.7, 95, 18, 7.3, 2, '中度', 0, 1, 1, 0, 0, 2, 5, 5, 100.00, 0, 82.80, '一般', '中风险', 'DEV_004', 1, '2026-03-05 09:30:00', '2026-03-05 09:30:00');
INSERT INTO `tb_health_dashboard` VALUES (15, 1005, '***', 85, 1, '2026-03-05', '10:00:00', 90, 143, 96, 7.3, 37.0, 92, 20, 6.2, 1, '重度', 1, 1, 1, 1, 0, 4, 6, 5, 83.33, 0, 68.70, '较差', '高风险', 'DEV_005', 1, '2026-03-05 10:00:00', '2026-03-05 10:00:00');

SET FOREIGN_KEY_CHECKS = 1;