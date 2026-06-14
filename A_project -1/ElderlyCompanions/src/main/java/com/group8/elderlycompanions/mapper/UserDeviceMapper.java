package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.UserDevice;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

@Mapper
public interface UserDeviceMapper {
    // 插入用户设备绑定关系
    int insert(UserDevice userDevice);
    
    // 根据用户ID和设备ID查询绑定关系
    UserDevice selectByUserIdAndDeviceId(UserDevice userDevice);
    
    // 根据用户ID查询绑定的所有设备
    List<UserDevice> selectByUserId(Integer userId);
    
    // 根据设备ID查询绑定的所有用户
    List<UserDevice> selectByDeviceId(Integer deviceId);
    
    // 删除用户设备绑定关系
    int deleteByUserIdAndDeviceId(UserDevice userDevice);
    
    // 根据用户ID删除所有绑定关系
    int deleteByUserId(Integer userId);
    
    // 根据设备ID删除所有绑定关系
    int deleteByDeviceId(Integer deviceId);
}