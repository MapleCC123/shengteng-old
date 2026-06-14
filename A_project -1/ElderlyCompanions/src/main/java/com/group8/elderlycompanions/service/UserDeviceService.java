package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.UserDevice;

import java.util.List;

public interface UserDeviceService {
    // 绑定设备到用户
    boolean bindDevice(UserDevice userDevice);
    
    // 解除设备绑定
    boolean unbindDevice(Integer userId, Integer deviceId);
    
    // 检查设备是否已绑定
    boolean isDeviceBound(Integer userId, Integer deviceId);
    
    // 获取用户绑定的所有设备
    List<UserDevice> getUserDevices(Integer userId);
    
    // 获取绑定到设备的所有用户
    List<UserDevice> getDeviceUsers(Integer deviceId);
    
    // 解除用户的所有设备绑定
    boolean unbindAllDevices(Integer userId);
    
    // 解除设备的所有用户绑定
    boolean unbindAllUsers(Integer deviceId);
}