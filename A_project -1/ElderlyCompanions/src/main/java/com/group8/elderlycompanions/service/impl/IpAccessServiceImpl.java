package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.IpAccess;
import com.group8.elderlycompanions.mapper.IpAccessMapper;
import com.group8.elderlycompanions.service.IpAccessService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class IpAccessServiceImpl implements IpAccessService {

    @Autowired
    private IpAccessMapper ipAccessMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String IP_ACCESS_LIST_KEY = "ipAccessList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addIpAccess(IpAccess ipAccess) {
        // 设置创建时间和更新时间
        ipAccess.setCreateTime(LocalDateTime.now());
        ipAccess.setUpdateTime(LocalDateTime.now());
        boolean success = ipAccessMapper.insert(ipAccess) > 0;
        if (success) {
            // 清除IP访问列表缓存
            redisUtil.delete(IP_ACCESS_LIST_KEY);
        }
        return success;
    }

    @Override
    public IpAccess getIpAccessById(Integer id) {
        return ipAccessMapper.selectById(id);
    }

    @Override
    public boolean updateIpAccess(IpAccess ipAccess) {
        // 更新时间
        ipAccess.setUpdateTime(LocalDateTime.now());
        boolean success = ipAccessMapper.updateById(ipAccess) > 0;
        if (success) {
            // 清除IP访问列表缓存
            redisUtil.delete(IP_ACCESS_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteIpAccess(Integer id) {
        boolean success = ipAccessMapper.deleteById(id) > 0;
        if (success) {
            // 清除IP访问列表缓存
            redisUtil.delete(IP_ACCESS_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<IpAccess> getAllIpAccesses() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(IP_ACCESS_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, IpAccess.class);
        }
        
        // 缓存不存在，从数据库查询
        List<IpAccess> ipAccesses = ipAccessMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(ipAccesses);
        redisUtil.set(IP_ACCESS_LIST_KEY, json, CACHE_EXPIRE);
        
        return ipAccesses;
    }

    @Override
    public List<IpAccess> getIpAccessesByType(Integer type) {
        return ipAccessMapper.selectByType(type);
    }

    @Override
    public boolean isIpAllowed(String ip) {
        IpAccess ipAccess = ipAccessMapper.selectByIp(ip);
        if (ipAccess == null) {
            return false;
        }
        // 检查IP是否过期
        if (ipAccess.getExpireTime() != null && ipAccess.getExpireTime().isBefore(LocalDateTime.now())) {
            return false;
        }
        // 类型为1表示允许访问
        return ipAccess.getType() == 1;
    }
}