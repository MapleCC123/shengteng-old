package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.HealthMonitorRecord;

import java.util.List;

public interface HealthMonitorRecordService {
    boolean addHealthMonitorRecord(HealthMonitorRecord healthMonitorRecord);
    HealthMonitorRecord getHealthMonitorRecordById(Integer id);
    boolean updateHealthMonitorRecord(HealthMonitorRecord healthMonitorRecord);
    boolean deleteHealthMonitorRecord(Integer id);
    List<HealthMonitorRecord> getAllHealthMonitorRecords();
    List<HealthMonitorRecord> getHealthMonitorRecordsByUserId(Integer userId);
    List<HealthMonitorRecord> getHealthMonitorRecordsByMonitorType(Integer monitorType);
    List<HealthMonitorRecord> getHealthMonitorRecordsBySource(Integer source);
}