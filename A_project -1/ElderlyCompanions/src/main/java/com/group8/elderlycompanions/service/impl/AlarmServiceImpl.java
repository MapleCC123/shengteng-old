package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.Alarm;
import com.group8.elderlycompanions.mapper.AlarmMapper;
import com.group8.elderlycompanions.service.AlarmService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class AlarmServiceImpl implements AlarmService {

    @Autowired
    private AlarmMapper alarmMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String ALARM_LIST_KEY = "alarmList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addAlarm(Alarm alarm) {
        // 设置创建时间和更新时间
        alarm.setCreateTime(LocalDateTime.now());
        alarm.setUpdateTime(LocalDateTime.now());
        boolean success = alarmMapper.insert(alarm) > 0;
        if (success) {
            // 清除报警列表缓存
            redisUtil.delete(ALARM_LIST_KEY);
        }
        return success;
    }

    @Override
    public Alarm getAlarmById(Integer id) {
        return alarmMapper.selectById(id);
    }

    @Override
    public boolean updateAlarm(Alarm alarm) {
        // 更新时间
        alarm.setUpdateTime(LocalDateTime.now());
        boolean success = alarmMapper.updateById(alarm) > 0;
        if (success) {
            // 清除报警列表缓存
            redisUtil.delete(ALARM_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteAlarm(Integer id) {
        boolean success = alarmMapper.deleteById(id) > 0;
        if (success) {
            // 清除报警列表缓存
            redisUtil.delete(ALARM_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<Alarm> getAllAlarms() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(ALARM_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, Alarm.class);
        }
        
        // 缓存不存在，从数据库查询
        List<Alarm> alarms = alarmMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(alarms);
        redisUtil.set(ALARM_LIST_KEY, json, CACHE_EXPIRE);
        
        return alarms;
    }

    @Override
    public List<Alarm> getAlarmsByUserId(Integer userId) {
        return alarmMapper.selectByUserId(userId);
    }

    @Override
    public List<Alarm> getAlarmsByType(Integer type) {
        return alarmMapper.selectByType(type);
    }

    @Override
    public List<Alarm> getAlarmsByState(Integer state) {
        return alarmMapper.selectByState(state);
    }
}