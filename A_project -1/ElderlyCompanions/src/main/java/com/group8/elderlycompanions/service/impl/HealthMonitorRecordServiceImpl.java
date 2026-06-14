package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.HealthMonitorRecord;
import com.group8.elderlycompanions.mapper.HealthMonitorRecordMapper;
import com.group8.elderlycompanions.service.HealthMonitorRecordService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class HealthMonitorRecordServiceImpl implements HealthMonitorRecordService {

    @Autowired
    private HealthMonitorRecordMapper healthMonitorRecordMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String HEALTH_MONITOR_RECORD_LIST_KEY = "healthMonitorRecordList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addHealthMonitorRecord(HealthMonitorRecord healthMonitorRecord) {
        // 设置创建时间和更新时间
        healthMonitorRecord.setCreateTime(LocalDateTime.now());
        healthMonitorRecord.setUpdateTime(LocalDateTime.now());
        boolean success = healthMonitorRecordMapper.insert(healthMonitorRecord) > 0;
        if (success) {
            // 清除健康监测记录列表缓存
            redisUtil.delete(HEALTH_MONITOR_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public HealthMonitorRecord getHealthMonitorRecordById(Integer id) {
        return healthMonitorRecordMapper.selectById(id);
    }

    @Override
    public boolean updateHealthMonitorRecord(HealthMonitorRecord healthMonitorRecord) {
        // 更新时间
        healthMonitorRecord.setUpdateTime(LocalDateTime.now());
        boolean success = healthMonitorRecordMapper.updateById(healthMonitorRecord) > 0;
        if (success) {
            // 清除健康监测记录列表缓存
            redisUtil.delete(HEALTH_MONITOR_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteHealthMonitorRecord(Integer id) {
        boolean success = healthMonitorRecordMapper.deleteById(id) > 0;
        if (success) {
            // 清除健康监测记录列表缓存
            redisUtil.delete(HEALTH_MONITOR_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<HealthMonitorRecord> getAllHealthMonitorRecords() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(HEALTH_MONITOR_RECORD_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, HealthMonitorRecord.class);
        }
        
        // 缓存不存在，从数据库查询
        List<HealthMonitorRecord> healthMonitorRecords = healthMonitorRecordMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(healthMonitorRecords);
        redisUtil.set(HEALTH_MONITOR_RECORD_LIST_KEY, json, CACHE_EXPIRE);
        
        return healthMonitorRecords;
    }

    @Override
    public List<HealthMonitorRecord> getHealthMonitorRecordsByUserId(Integer userId) {
        return healthMonitorRecordMapper.selectByUserId(userId);
    }

    @Override
    public List<HealthMonitorRecord> getHealthMonitorRecordsByMonitorType(Integer monitorType) {
        return healthMonitorRecordMapper.selectByMonitorType(monitorType);
    }

    @Override
    public List<HealthMonitorRecord> getHealthMonitorRecordsBySource(Integer source) {
        return healthMonitorRecordMapper.selectBySource(source);
    }
}