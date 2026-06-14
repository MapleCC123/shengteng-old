package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.LoginFail;
import com.group8.elderlycompanions.mapper.LoginFailMapper;
import com.group8.elderlycompanions.service.LoginFailService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class LoginFailServiceImpl implements LoginFailService {

    @Autowired
    private LoginFailMapper loginFailMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String LOGIN_FAIL_LIST_KEY = "loginFailList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addLoginFail(LoginFail loginFail) {
        // 设置创建时间和更新时间
        loginFail.setCreateTime(LocalDateTime.now());
        loginFail.setUpdateTime(LocalDateTime.now());
        boolean success = loginFailMapper.insert(loginFail) > 0;
        if (success) {
            // 清除登录失败记录列表缓存
            redisUtil.delete(LOGIN_FAIL_LIST_KEY);
        }
        return success;
    }

    @Override
    public LoginFail getLoginFailById(Integer id) {
        return loginFailMapper.selectById(id);
    }

    @Override
    public boolean updateLoginFail(LoginFail loginFail) {
        // 更新时间
        loginFail.setUpdateTime(LocalDateTime.now());
        boolean success = loginFailMapper.updateById(loginFail) > 0;
        if (success) {
            // 清除登录失败记录列表缓存
            redisUtil.delete(LOGIN_FAIL_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteLoginFail(Integer id) {
        boolean success = loginFailMapper.deleteById(id) > 0;
        if (success) {
            // 清除登录失败记录列表缓存
            redisUtil.delete(LOGIN_FAIL_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<LoginFail> getAllLoginFails() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(LOGIN_FAIL_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, LoginFail.class);
        }
        
        // 缓存不存在，从数据库查询
        List<LoginFail> loginFails = loginFailMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(loginFails);
        redisUtil.set(LOGIN_FAIL_LIST_KEY, json, CACHE_EXPIRE);
        
        return loginFails;
    }

    @Override
    public List<LoginFail> getLoginFailsByUserId(Integer userId) {
        return loginFailMapper.selectByUserId(userId);
    }

    @Override
    public List<LoginFail> getLoginFailsByIp(String ip) {
        return loginFailMapper.selectByIp(ip);
    }

    @Override
    public int getFailCountByIp(String ip) {
        return loginFailMapper.countByIp(ip);
    }
}