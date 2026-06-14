package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.UseMedicine;
import com.group8.elderlycompanions.mapper.UseMedicineMapper;
import com.group8.elderlycompanions.service.UseMedicineService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class UseMedicineServiceImpl implements UseMedicineService {

    @Autowired
    private UseMedicineMapper useMedicineMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String USE_MEDICINE_LIST_KEY = "useMedicineList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addUseMedicine(UseMedicine useMedicine) {
        // 设置创建时间和更新时间
        useMedicine.setCreateTime(LocalDateTime.now());
        useMedicine.setUpdateTime(LocalDateTime.now());
        boolean success = useMedicineMapper.insert(useMedicine) > 0;
        if (success) {
            // 清除用药提醒列表缓存
            redisUtil.delete(USE_MEDICINE_LIST_KEY);
        }
        return success;
    }

    @Override
    public UseMedicine getUseMedicineById(Long id) {
        return useMedicineMapper.selectById(id);
    }

    @Override
    public boolean updateUseMedicine(UseMedicine useMedicine) {
        // 更新时间
        useMedicine.setUpdateTime(LocalDateTime.now());
        boolean success = useMedicineMapper.updateById(useMedicine) > 0;
        if (success) {
            // 清除用药提醒列表缓存
            redisUtil.delete(USE_MEDICINE_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteUseMedicine(Long id) {
        boolean success = useMedicineMapper.deleteById(id) > 0;
        if (success) {
            // 清除用药提醒列表缓存
            redisUtil.delete(USE_MEDICINE_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<UseMedicine> getAllUseMedicines() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(USE_MEDICINE_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, UseMedicine.class);
        }
        
        // 缓存不存在，从数据库查询
        List<UseMedicine> useMedicines = useMedicineMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(useMedicines);
        redisUtil.set(USE_MEDICINE_LIST_KEY, json, CACHE_EXPIRE);
        
        return useMedicines;
    }

    @Override
    public List<UseMedicine> getUseMedicinesByUserId(Long userId) {
        return useMedicineMapper.selectByUserId(userId);
    }

    @Override
    public List<UseMedicine> getEnabledUseMedicines() {
        return useMedicineMapper.selectEnabled();
    }
}