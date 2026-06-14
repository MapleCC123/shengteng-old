package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.dto.UserLoginDTO;
import com.group8.elderlycompanions.entity.User;

import java.util.List;

public interface UserService {
    // 添加用户
    boolean addUser(User user);
    
    // 根据ID获取用户
    User getUserById(Integer id);
    
    // 更新用户
    boolean updateUser(User user);
    
    // 删除用户
    boolean deleteUser(Integer id);
    
    // 获取所有用户
    List<User> getAllUsers();
    
    // 用户登录
    UserLoginDTO userLogin(User user);
}