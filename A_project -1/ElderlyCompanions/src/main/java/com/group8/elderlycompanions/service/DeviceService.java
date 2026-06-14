package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.Device;

import java.util.List;

public interface DeviceService {
    // 添加设备
    boolean addDevice(Device device);
    
    // 根据ID获取设备
    Device getDeviceById(Integer id);
    
    // 更新设备
    boolean updateDevice(Device device);
    
    // 删除设备
    boolean deleteDevice(Integer id);
    
    // 获取所有设备
    List<Device> getAllDevices();
    
    // 根据用户名称获取设备
    List<Device> getDevicesByUserName(String userName);
}