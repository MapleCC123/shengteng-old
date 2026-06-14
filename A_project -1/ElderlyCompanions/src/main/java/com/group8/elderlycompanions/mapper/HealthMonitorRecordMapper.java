package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.HealthMonitorRecord;

import java.util.List;

public interface HealthMonitorRecordMapper {
    int insert(HealthMonitorRecord healthMonitorRecord);
    HealthMonitorRecord selectById(Integer id);
    int updateById(HealthMonitorRecord healthMonitorRecord);
    int deleteById(Integer id);
    List<HealthMonitorRecord> selectAll();
    List<HealthMonitorRecord> selectByUserId(Integer userId);
    List<HealthMonitorRecord> selectByMonitorType(Integer monitorType);
    List<HealthMonitorRecord> selectBySource(Integer source);
}