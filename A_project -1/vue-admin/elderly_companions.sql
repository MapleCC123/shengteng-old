/*
 Navicat Premium Data Transfer

 Source Server         : *********
 Source Server Type    : MySQL
 Source Server Version : 80045 (8.0.45-0ubuntu0.22.04.1)
 Source Host           : *********
 Source Schema         : elderly_companions

 Target Server Type    : MySQL
 Target Server Version : 80045 (8.0.45-0ubuntu0.22.04.1)
 File Encoding         : 65001

 Date: 06/03/2026 09:24:03
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for tb_admin
-- ----------------------------
DROP TABLE IF EXISTS `tb_admin`;
CREATE TABLE `tb_admin`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '管理员ID',
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '登录账号',
  `password` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '密码（建议存储加密后的值）',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '管理员账户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_admin
-- ----------------------------
INSERT INTO `tb_admin` VALUES (1, 'admin', '********', '2026-01-21 10:55:49', '2026-01-21 10:55:49');

-- ----------------------------
-- Table structure for tb_alarm
-- ----------------------------
DROP TABLE IF EXISTS `tb_alarm`;
CREATE TABLE `tb_alarm`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，自增',
  `user_id` int NOT NULL COMMENT '用户ID，关联tb_user.id',
  `type` tinyint NOT NULL COMMENT '警告类型：1-跌倒，2-长时间静止，3-健康数据异常',
  `video` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '告警现场视频，云存储链接',
  `state` tinyint NULL DEFAULT 0 COMMENT '是否处理：0-未处理（子女未查看），1-已处理（子女已查看）',
  `alarm_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '告警发生时间',
  `process_time` timestamp NULL DEFAULT NULL COMMENT '处理时间（子女查看/处理时间）',
  `creat_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE COMMENT '用户ID索引，提升关联查询效率',
  INDEX `idx_alarm_time`(`alarm_time` ASC) USING BTREE COMMENT '告警时间索引，方便按时间范围查询',
  INDEX `idx_state`(`state` ASC) USING BTREE COMMENT '处理状态索引，提升筛选未处理告警的效率'
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '警告消息表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_alarm
-- ----------------------------

-- ----------------------------
-- Table structure for tb_call_record
-- ----------------------------
DROP TABLE IF EXISTS `tb_call_record`;
CREATE TABLE `tb_call_record`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `caller_id` bigint NOT NULL COMMENT '主叫用户ID',
  `callee_id` bigint NOT NULL COMMENT '被叫用户ID',
  `start_time` datetime NOT NULL COMMENT '通话开始时间',
  `end_time` datetime NULL DEFAULT NULL COMMENT '通话结束时间',
  `duration` int NULL DEFAULT NULL COMMENT '通话时长（单位：秒）',
  `recording` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '录音文件路径或标识',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_caller_id`(`caller_id` ASC) USING BTREE,
  INDEX `idx_callee_id`(`callee_id` ASC) USING BTREE,
  INDEX `idx_time_range`(`start_time` ASC, `end_time` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '通话记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_call_record
-- ----------------------------

-- ----------------------------
-- Table structure for tb_contacts
-- ----------------------------
DROP TABLE IF EXISTS `tb_contacts`;
CREATE TABLE `tb_contacts`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，自增',
  `user_id` int NOT NULL COMMENT '用户ID，关联tb_user.id',
  `name` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '联系人姓名',
  `phone` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '联系人号码（11位手机号）',
  `relationship` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '与用户的关系，如儿子、女儿、邻居等',
  `is_primary` tinyint NULL DEFAULT 0 COMMENT '是否主联系人：0-否，1-是',
  `creat_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_phone`(`phone` ASC) USING BTREE COMMENT '手机号唯一索引，防止重复',
  UNIQUE INDEX `uk_user_primary`(`user_id` ASC, `is_primary` ASC) USING BTREE COMMENT '每个用户仅1个主联系人（is_primary=1时唯一）',
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE COMMENT '用户ID索引，提升关联查询效率'
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '紧急联系人表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_contacts
-- ----------------------------

-- ----------------------------
-- Table structure for tb_device
-- ----------------------------
DROP TABLE IF EXISTS `tb_device`;
CREATE TABLE `tb_device`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `device_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '设备编号（硬件唯一标识）',
  `device_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '树莓派监控' COMMENT '设备名称',
  `user_name` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '关联的用户名',
  `create_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `state` tinyint NOT NULL DEFAULT 1 COMMENT '设备状态：1正常；2异常；3关机',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `device_no`(`device_no` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_device
-- ----------------------------
INSERT INTO `tb_device` VALUES (1, 'DEV_001', '树莓派监控', '***', '2026-01-26 17:33:16', '2026-03-03 09:55:03', 1);
INSERT INTO `tb_device` VALUES (2, 'DEV_002', '树莓派监控', '***', '2026-01-26 17:33:16', '2026-03-03 09:55:03', 1);

-- ----------------------------
-- Table structure for tb_enviroment
-- ----------------------------
DROP TABLE IF EXISTS `tb_enviroment`;
CREATE TABLE `tb_enviroment`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` bigint NOT NULL COMMENT '所属用户ID',
  `details` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '环境记录详情（如温湿度、环境描述等）',
  `record_time` datetime NOT NULL COMMENT '环境记录时间',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_record_time`(`record_time` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '环境记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_enviroment
-- ----------------------------

-- ----------------------------
-- Table structure for tb_health_monitor_record
-- ----------------------------
DROP TABLE IF EXISTS `tb_health_monitor_record`;
CREATE TABLE `tb_health_monitor_record`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` bigint NOT NULL COMMENT '所属用户ID',
  `monitor_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '监测类型（如心率、血压、血糖、体温等）',
  `monitor_value` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '监测数值（支持多维度值，如\"120/80\"（血压）、\"75\"（心率））',
  `monitor_time` datetime NOT NULL COMMENT '监测时间',
  `source` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '数据来源（如手动录入、智能设备、医院检测等）',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_type_time`(`user_id` ASC, `monitor_type` ASC, `monitor_time` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '健康监测记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_health_monitor_record
-- ----------------------------

-- ----------------------------
-- Table structure for tb_ip_access
-- ----------------------------
DROP TABLE IF EXISTS `tb_ip_access`;
CREATE TABLE `tb_ip_access`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `ip` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'IP地址（支持IPv4/IPv6）',
  `type` tinyint(1) NOT NULL COMMENT '访问类型（0-禁止访问，1-允许访问）',
  `expire_time` datetime NULL DEFAULT NULL COMMENT '权限过期时间（NULL表示永久有效）',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_ip`(`ip` ASC) USING BTREE COMMENT 'IP地址唯一，避免重复配置',
  INDEX `idx_expire_time`(`expire_time` ASC) USING BTREE COMMENT '按过期时间筛选有效/失效IP'
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = 'IP访问权限表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_ip_access
-- ----------------------------

-- ----------------------------
-- Table structure for tb_login_fail
-- ----------------------------
DROP TABLE IF EXISTS `tb_login_fail`;
CREATE TABLE `tb_login_fail`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` bigint NOT NULL COMMENT '登录失败的用户ID',
  `ip` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '登录IP地址（支持IPv4/IPv6）',
  `fail_time` datetime NOT NULL COMMENT '登录失败时间',
  `device_info` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '设备信息（如浏览器/手机型号等）',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE COMMENT '按用户查询登录失败记录',
  INDEX `idx_fail_time`(`fail_time` ASC) USING BTREE COMMENT '按时间范围统计登录失败次数',
  INDEX `idx_ip`(`ip` ASC) USING BTREE COMMENT '按IP排查恶意登录源'
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '登录失败记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_login_fail
-- ----------------------------

-- ----------------------------
-- Table structure for tb_message
-- ----------------------------
DROP TABLE IF EXISTS `tb_message`;
CREATE TABLE `tb_message`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` bigint NOT NULL COMMENT '消息所属用户ID',
  `content` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息内容（通知/提醒文本）',
  `exec_time` datetime NOT NULL COMMENT '消息执行/推送时间',
  `type` tinyint NOT NULL COMMENT '消息类型（1-系统通知，2-健康提醒，3-通话提醒，4-其他）',
  `status` tinyint NOT NULL DEFAULT 0 COMMENT '消息状态（0-未读，1-已读，2-已执行，3-已失效）',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_type`(`user_id` ASC, `type` ASC) USING BTREE COMMENT '按用户+类型筛选消息',
  INDEX `idx_exec_time`(`exec_time` ASC) USING BTREE COMMENT '按执行时间筛选待推送消息',
  INDEX `idx_status`(`status` ASC) USING BTREE COMMENT '按状态筛选未读/已读消息'
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '消息通知表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_message
-- ----------------------------

-- ----------------------------
-- Table structure for tb_use_medicine
-- ----------------------------
DROP TABLE IF EXISTS `tb_use_medicine`;
CREATE TABLE `tb_use_medicine`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `user_id` bigint NOT NULL COMMENT '用药提醒所属用户ID',
  `medicine` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '药品名称',
  `amount` decimal(10, 2) NOT NULL COMMENT '用药剂量（支持小数，如0.5片、2.5毫升）',
  `unit` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '剂量单位（片、毫升、粒、袋等）',
  `remind_time` datetime NOT NULL COMMENT '提醒时间',
  `repeat_days` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '重复周期（如\"1,3,5\"代表周一/三/五，\"daily\"代表每天）',
  `is_enabled` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否启用提醒（0-禁用，1-启用）',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE COMMENT '按用户查询用药提醒',
  INDEX `idx_remind_time`(`remind_time` ASC) USING BTREE COMMENT '按提醒时间筛选待提醒记录',
  INDEX `idx_is_enabled`(`is_enabled` ASC) USING BTREE COMMENT '筛选启用/禁用的提醒'
) ENGINE = InnoDB AUTO_INCREMENT = 11 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '用药提醒表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_use_medicine
-- ----------------------------
INSERT INTO `tb_use_medicine` VALUES (1, 1, '阿司匹林肠溶片', 1.00, '片', '2024-06-01 08:00:00', '1,2,3,4,5', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (2, 2, '二甲双胍缓释片', 0.50, '片', '2024-06-01 09:52:00', '1,3,5', 1, '2026-02-03 09:37:39', '2026-02-03 09:50:28');
INSERT INTO `tb_use_medicine` VALUES (3, 3, '缬沙坦胶囊', 80.00, 'mg', '2026-06-01 07:00:00', 'daily', 1, '2026-02-03 09:37:39', '2026-02-03 10:56:23');
INSERT INTO `tb_use_medicine` VALUES (4, 4, '吸入用布地奈德混悬液', 2.00, '支', '2024-06-01 20:00:00', '0,2,4,6', 0, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (5, 5, '葡萄糖酸钙口服溶液', 10.00, 'ml', '2024-06-01 15:00:00', '1,2,3,4,5,6,7', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (6, 6, '盐酸西替利嗪片', 1.00, '片', '2024-06-01 22:00:00', '6,0', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (7, 7, '连花清瘟胶囊', 4.00, '粒', '2024-06-01 19:30:00', '1,2,3,4,5', 0, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (8, 8, '蒙脱石散', 3.00, '袋', '2024-06-01 14:00:00', '1,3,5', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (9, 9, '碘伏消毒液', 5.00, 'ml', '2024-06-01 10:00:00', '0,1,2,3,4,5,6', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');
INSERT INTO `tb_use_medicine` VALUES (10, 10, '人工牛黄甲硝唑胶囊', 2.00, '粒', '2024-06-01 12:00:00', '1,2,3,4,5,6,7', 1, '2026-02-03 09:37:39', '2026-02-03 09:40:13');

-- ----------------------------
-- Table structure for tb_user
-- ----------------------------
DROP TABLE IF EXISTS `tb_user`;
CREATE TABLE `tb_user`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `phone` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '手机号',
  `full_name` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '真实姓名',
  `nick_name` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '昵称',
  `password` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '密码(MD5加密)',
  `icon` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '头像URL',
  `creat_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `state` tinyint(1) NOT NULL DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_phone`(`phone` ASC) USING BTREE COMMENT '手机号唯一约束',
  INDEX `idx_full_name`(`full_name` ASC) USING BTREE COMMENT '姓名索引',
  INDEX `idx_nick_name`(`nick_name` ASC) USING BTREE COMMENT '昵称索引'
) ENGINE = InnoDB AUTO_INCREMENT = 7 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '用户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_user
-- ----------------------------
INSERT INTO `tb_user` VALUES (1, '***********', '***', '***', '********', 'https://elderly-companions.oss-cn-chengdu.aliyuncs.com/用户默认头像.png', '2026-01-21 10:55:49', '2026-03-04 16:09:16', 1);
INSERT INTO `tb_user` VALUES (4, '***********', '***', '***', '********', 'https://via.placeholder.com/100', '2026-03-04 10:52:28', '2026-03-04 10:52:28', 1);
INSERT INTO `tb_user` VALUES (5, '***********', '***', '***', '********', 'https://via.placeholder.com/100', '2026-03-04 16:08:37', '2026-03-04 16:08:37', 1);
INSERT INTO `tb_user` VALUES (6, '***********', '***', '***', '********', 'https://via.placeholder.com/100', '2026-03-04 16:08:55', '2026-03-04 16:08:55', 1);

-- ----------------------------
-- Table structure for tb_user_device
-- ----------------------------
DROP TABLE IF EXISTS `tb_user_device`;
CREATE TABLE `tb_user_device`  (
  `user_id` int NOT NULL COMMENT '关联用户表 tb_user 的主键 id',
  `device_id` int NOT NULL COMMENT '关联设备表 tb_device 的主键 id',
  `create_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '用户绑定设备的时间',
  PRIMARY KEY (`user_id`, `device_id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_device_id`(`device_id` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '用户与设备的多对多关联表（逻辑外键设计，关联完整性由应用层代码保证）' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tb_user_device
-- ----------------------------
INSERT INTO `tb_user_device` VALUES (1, 1, '2026-01-26 17:42:35');

SET FOREIGN_KEY_CHECKS = 1;
