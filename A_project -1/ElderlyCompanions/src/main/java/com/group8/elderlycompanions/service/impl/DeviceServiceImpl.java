package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.Device;
import com.group8.elderlycompanions.mapper.DeviceMapper;
import com.group8.elderlycompanions.service.DeviceService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class DeviceServiceImpl implements DeviceService {

    @Autowired
    private DeviceMapper deviceMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String DEVICE_LIST_KEY = "deviceList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addDevice(Device device) {
        // 设置创建时间和更新时间
        device.setCreateTime(LocalDateTime.now());
        device.setUpdateTime(LocalDateTime.now());
        boolean success = deviceMapper.insert(device) > 0;
        if (success) {
            // 清除设备列表缓存
            redisUtil.delete(DEVICE_LIST_KEY);
        }
        return success;
    }

    @Override
    public Device getDeviceById(Integer id) {
        return deviceMapper.selectById(id);
    }

    @Override
    public boolean updateDevice(Device device) {
        // 更新时间
        device.setUpdateTime(LocalDateTime.now());
        boolean success = deviceMapper.updateById(device) > 0;
        if (success) {
            // 清除设备列表缓存
            redisUtil.delete(DEVICE_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteDevice(Integer id) {
        boolean success = deviceMapper.deleteById(id) > 0;
        if (success) {
            // 清除设备列表缓存
            redisUtil.delete(DEVICE_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<Device> getAllDevices() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(DEVICE_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, Device.class);
        }
        
        // 缓存不存在，从数据库查询
        List<Device> devices = deviceMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(devices);
        redisUtil.set(DEVICE_LIST_KEY, json, CACHE_EXPIRE);
        
        return devices;
    }

    @Override
    public List<Device> getDevicesByUserName(String userName) {
        return deviceMapper.selectByUserName(userName);
    }
}