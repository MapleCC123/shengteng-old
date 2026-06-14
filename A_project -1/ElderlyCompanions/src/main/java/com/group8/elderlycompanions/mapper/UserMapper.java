package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.User;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

@Mapper
public interface UserMapper {
    // 插入用户
    int insert(User user);
    
    // 根据ID查询用户
    User selectById(Integer id);
    
    // 根据ID更新用户
    int updateById(User user);
    
    // 根据ID删除用户
    int deleteById(Integer id);
    
    // 查询所有用户
    List<User> selectAll();
    
    // 根据手机号和密码查询用户
    User selectByPhoneAndPassword(User user);
}