package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class HealthMonitorRecord {
    private Integer id;
    private Integer userId;
    private Integer monitorType;
    private String monitorValue;
    private LocalDateTime monitorTime;
    private Integer source;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}