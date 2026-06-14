package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class HealthDashboard {
    private Long id;
    private Long userId;
    private String userName;
    private Integer age;
    private Integer gender;
    private LocalDate recordDate;
    private LocalTime recordTime;
    
    // 核心健康指标
    private Integer heartRate;
    private Integer systolicBp;
    private Integer diastolicBp;
    private BigDecimal bloodSugar;
    private BigDecimal bodyTemperature;
    private Integer oxygenSaturation;
    private Integer respirationRate;
    private BigDecimal sleepDuration;
    private Integer sleepQuality;
    private String activityLevel;
    
    // 异常预警相关
    private Integer isHeartRateAbnormal;
    private Integer isBloodPressureAbnormal;
    private Integer isBloodSugarAbnormal;
    private Integer isTemperatureAbnormal;
    private Integer isOxygenAbnormal;
    private Integer abnormalCount;
    
    // 用药依从性相关
    private Integer totalMedicineCount;
    private Integer takenMedicineCount;
    private BigDecimal medicineAdherence;
    private Integer isMedicineAbnormal;
    
    // 健康状况相关
    private BigDecimal healthScore;
    private String healthStatus;
    private String riskLevel;
    
    // 设备相关
    private String deviceId;
    private Integer isOnline;
    
    // 时间戳
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}