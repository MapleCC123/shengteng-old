package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.Enviroment;
import com.group8.elderlycompanions.mapper.EnviromentMapper;
import com.group8.elderlycompanions.service.EnviromentService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class EnviromentServiceImpl implements EnviromentService {

    @Autowired
    private EnviromentMapper enviromentMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String ENVIROMENT_LIST_KEY = "enviromentList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addEnviroment(Enviroment enviroment) {
        // 设置创建时间和更新时间
        enviroment.setCreateTime(LocalDateTime.now());
        enviroment.setUpdateTime(LocalDateTime.now());
        boolean success = enviromentMapper.insert(enviroment) > 0;
        if (success) {
            // 清除环境记录列表缓存
            redisUtil.delete(ENVIROMENT_LIST_KEY);
        }
        return success;
    }

    @Override
    public Enviroment getEnviromentById(Integer id) {
        return enviromentMapper.selectById(id);
    }

    @Override
    public boolean updateEnviroment(Enviroment enviroment) {
        // 更新时间
        enviroment.setUpdateTime(LocalDateTime.now());
        boolean success = enviromentMapper.updateById(enviroment) > 0;
        if (success) {
            // 清除环境记录列表缓存
            redisUtil.delete(ENVIROMENT_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteEnviroment(Integer id) {
        boolean success = enviromentMapper.deleteById(id) > 0;
        if (success) {
            // 清除环境记录列表缓存
            redisUtil.delete(ENVIROMENT_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<Enviroment> getAllEnviroments() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(ENVIROMENT_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, Enviroment.class);
        }
        
        // 缓存不存在，从数据库查询
        List<Enviroment> enviroments = enviromentMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(enviroments);
        redisUtil.set(ENVIROMENT_LIST_KEY, json, CACHE_EXPIRE);
        
        return enviroments;
    }

    @Override
    public List<Enviroment> getEnviromentsByUserId(Integer userId) {
        return enviromentMapper.selectByUserId(userId);
    }
}