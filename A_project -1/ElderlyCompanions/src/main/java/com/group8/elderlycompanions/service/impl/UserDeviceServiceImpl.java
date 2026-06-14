package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.UserDevice;
import com.group8.elderlycompanions.mapper.UserDeviceMapper;
import com.group8.elderlycompanions.service.UserDeviceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class UserDeviceServiceImpl implements UserDeviceService {

    @Autowired
    private UserDeviceMapper userDeviceMapper;

    @Override
    public boolean bindDevice(UserDevice userDevice) {
        // 检查是否已绑定
        if (isDeviceBound(userDevice.getUserId(), userDevice.getDeviceId())) {
            return false;
        }
        // 设置创建时间
        userDevice.setCreateTime(LocalDateTime.now());
        return userDeviceMapper.insert(userDevice) > 0;
    }

    @Override
    public boolean unbindDevice(Integer userId, Integer deviceId) {
        UserDevice userDevice = new UserDevice();
        userDevice.setUserId(userId);
        userDevice.setDeviceId(deviceId);
        return userDeviceMapper.deleteByUserIdAndDeviceId(userDevice) > 0;
    }

    @Override
    public boolean isDeviceBound(Integer userId, Integer deviceId) {
        UserDevice userDevice = new UserDevice();
        userDevice.setUserId(userId);
        userDevice.setDeviceId(deviceId);
        return userDeviceMapper.selectByUserIdAndDeviceId(userDevice) != null;
    }

    @Override
    public List<UserDevice> getUserDevices(Integer userId) {
        return userDeviceMapper.selectByUserId(userId);
    }

    @Override
    public List<UserDevice> getDeviceUsers(Integer deviceId) {
        return userDeviceMapper.selectByDeviceId(deviceId);
    }

    @Override
    public boolean unbindAllDevices(Integer userId) {
        return userDeviceMapper.deleteByUserId(userId) > 0;
    }

    @Override
    public boolean unbindAllUsers(Integer deviceId) {
        return userDeviceMapper.deleteByDeviceId(deviceId) > 0;
    }
}