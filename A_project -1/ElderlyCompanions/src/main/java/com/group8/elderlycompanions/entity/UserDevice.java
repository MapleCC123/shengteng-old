package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * 用户-设备多对多关联表实体类（对应 tb_user_device）
 * 存储用户与设备的绑定关系及绑定时间
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class UserDevice {

    /**
     * 关联用户表 tb_user 的主键 id（对应表中 user_id）
     */
    private Integer userId;

    /**
     * 关联设备表 tb_device 的主键 id（对应表中 device_id）
     */
    private Integer deviceId;

    /**
     * 用户绑定设备的时间（对应表中 create_time，使用 LocalDateTime 适配 MySQL TIMESTAMP）
     */
    private LocalDateTime createTime;
}