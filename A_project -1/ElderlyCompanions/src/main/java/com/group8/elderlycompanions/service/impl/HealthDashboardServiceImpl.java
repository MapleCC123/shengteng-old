package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.HealthDashboard;
import com.group8.elderlycompanions.mapper.HealthDashboardMapper;
import com.group8.elderlycompanions.service.HealthDashboardService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Service
public class HealthDashboardServiceImpl implements HealthDashboardService {

    @Autowired
    private HealthDashboardMapper healthDashboardMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String HEALTH_DASHBOARD_LIST_KEY = "healthDashboardList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addHealthDashboard(HealthDashboard healthDashboard) {
        // 设置创建时间和更新时间
        healthDashboard.setCreateTime(LocalDateTime.now());
        healthDashboard.setUpdateTime(LocalDateTime.now());
        boolean success = healthDashboardMapper.insert(healthDashboard) > 0;
        if (success) {
            // 清除健康数据看板列表缓存
            redisUtil.delete(HEALTH_DASHBOARD_LIST_KEY);
        }
        return success;
    }

    @Override
    public HealthDashboard getHealthDashboardById(Long id) {
        return healthDashboardMapper.selectById(id);
    }

    @Override
    public boolean updateHealthDashboard(HealthDashboard healthDashboard) {
        // 更新时间
        healthDashboard.setUpdateTime(LocalDateTime.now());
        boolean success = healthDashboardMapper.updateById(healthDashboard) > 0;
        if (success) {
            // 清除健康数据看板列表缓存
            redisUtil.delete(HEALTH_DASHBOARD_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteHealthDashboard(Long id) {
        boolean success = healthDashboardMapper.deleteById(id) > 0;
        if (success) {
            // 清除健康数据看板列表缓存
            redisUtil.delete(HEALTH_DASHBOARD_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<HealthDashboard> getAllHealthDashboards() {
        // 暂时跳过缓存，直接从数据库查询
        List<HealthDashboard> healthDashboards = healthDashboardMapper.selectAll();
        System.out.println("从数据库查询到的健康数据条数: " + healthDashboards.size());
        System.out.println("包含的用户ID: " + healthDashboards.stream().map(HealthDashboard::getUserId).toList());
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(healthDashboards);
        redisUtil.set(HEALTH_DASHBOARD_LIST_KEY, json, CACHE_EXPIRE);
        
        return healthDashboards;
    }

    @Override
    public List<HealthDashboard> getHealthDashboardsByUserId(Long userId) {
        return healthDashboardMapper.selectByUserId(userId);
    }

    @Override
    public List<HealthDashboard> getHealthDashboardsByRecordDate(LocalDate recordDate) {
        return healthDashboardMapper.selectByRecordDate(recordDate);
    }

    @Override
    public List<HealthDashboard> getHealthDashboardsByHealthStatus(String healthStatus) {
        return healthDashboardMapper.selectByHealthStatus(healthStatus);
    }

    @Override
    public List<HealthDashboard> getHealthDashboardsByRiskLevel(String riskLevel) {
        return healthDashboardMapper.selectByRiskLevel(riskLevel);
    }

    @Override
    public List<HealthDashboard> getHealthDashboardsByUserIdAndRecordDate(Long userId, LocalDate recordDate) {
        return healthDashboardMapper.selectByUserIdAndRecordDate(userId, recordDate);
    }
}