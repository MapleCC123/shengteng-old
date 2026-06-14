package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.HealthDashboard;

import java.time.LocalDate;
import java.util.List;

public interface HealthDashboardMapper {
    int insert(HealthDashboard healthDashboard);
    HealthDashboard selectById(Long id);
    int updateById(HealthDashboard healthDashboard);
    int deleteById(Long id);
    List<HealthDashboard> selectAll();
    List<HealthDashboard> selectByUserId(Long userId);
    List<HealthDashboard> selectByRecordDate(LocalDate recordDate);
    List<HealthDashboard> selectByHealthStatus(String healthStatus);
    List<HealthDashboard> selectByRiskLevel(String riskLevel);
    List<HealthDashboard> selectByUserIdAndRecordDate(Long userId, LocalDate recordDate);
}