package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.HealthDashboard;

import java.time.LocalDate;
import java.util.List;

public interface HealthDashboardService {
    boolean addHealthDashboard(HealthDashboard healthDashboard);
    HealthDashboard getHealthDashboardById(Long id);
    boolean updateHealthDashboard(HealthDashboard healthDashboard);
    boolean deleteHealthDashboard(Long id);
    List<HealthDashboard> getAllHealthDashboards();
    List<HealthDashboard> getHealthDashboardsByUserId(Long userId);
    List<HealthDashboard> getHealthDashboardsByRecordDate(LocalDate recordDate);
    List<HealthDashboard> getHealthDashboardsByHealthStatus(String healthStatus);
    List<HealthDashboard> getHealthDashboardsByRiskLevel(String riskLevel);
    List<HealthDashboard> getHealthDashboardsByUserIdAndRecordDate(Long userId, LocalDate recordDate);
}