package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.config.JwtUtil;
import com.group8.elderlycompanions.dto.UserLoginDTO;
import com.group8.elderlycompanions.entity.User;
import com.group8.elderlycompanions.mapper.UserMapper;
import com.group8.elderlycompanions.service.UserService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class UserServiceImpl implements UserService {

    @Autowired
    private UserMapper userMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    @Autowired
    private JwtUtil jwtUtil;
    
    private static final String USER_LIST_KEY = "userList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addUser(User user) {
        // 设置创建时间和更新时间
        user.setCreateTime(LocalDateTime.now());
        user.setUpdateTime(LocalDateTime.now());
        // 设置默认状态为1（正常）
        if (user.getState() == null) {
            user.setState(1);
        }
        // 对密码进行MD5加密
        if (user.getPassword() != null && !user.getPassword().isEmpty()) {
            user.setPassword(md5Encrypt(user.getPassword()));
        }
        boolean success = userMapper.insert(user) > 0;
        if (success) {
            // 清除用户列表缓存
            redisUtil.delete(USER_LIST_KEY);
        }
        return success;
    }
    
    // MD5加密方法
    private String md5Encrypt(String password) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("MD5");
            byte[] array = md.digest(password.getBytes());
            StringBuilder sb = new StringBuilder();
            for (byte b : array) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (java.security.NoSuchAlgorithmException e) {
            e.printStackTrace();
            return password;
        }
    }

    @Override
    public User getUserById(Integer id) {
        return userMapper.selectById(id);
    }

    @Override
    public boolean updateUser(User user) {
        // 更新时间
        user.setUpdateTime(LocalDateTime.now());
        boolean success = userMapper.updateById(user) > 0;
        if (success) {
            // 清除用户列表缓存
            redisUtil.delete(USER_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteUser(Integer id) {
        boolean success = userMapper.deleteById(id) > 0;
        if (success) {
            // 清除用户列表缓存
            redisUtil.delete(USER_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<User> getAllUsers() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(USER_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, User.class);
        }
        
        // 缓存不存在，从数据库查询
        List<User> users = userMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(users);
        redisUtil.set(USER_LIST_KEY, json, CACHE_EXPIRE);
        
        return users;
    }

    @Override
    public UserLoginDTO userLogin(User user) {
        // 记录用户登录请求
        System.out.println("用户 " + user.getPhone() + " 发送登录请求");
        
        // 根据手机号和密码查询用户
        User loginUser = userMapper.selectByPhoneAndPassword(user);
        
        // 判断用户是否存在
        if (loginUser != null) {
            // 登录成功，创建并返回UserLoginDTO对象
            UserLoginDTO userLoginDTO = new UserLoginDTO();
            userLoginDTO.setPhone(loginUser.getPhone());
            userLoginDTO.setFullName(loginUser.getFullName());
            // 生成JWT令牌
            String token = jwtUtil.generateToken(loginUser.getPhone());
            userLoginDTO.setToken(token);
            
            // 记录登录成功
            System.out.println("登录成功");
            return userLoginDTO;
        }
        
        // 登录失败，返回null
        System.out.println("登录失败");
        return null;
    }
}