package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.UserDevice;
import com.group8.elderlycompanions.service.UserDeviceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/user-device")
public class UserDeviceController {

    @Autowired
    private UserDeviceService userDeviceService;

    // 绑定设备到用户
    @PostMapping
    public Result bindDevice(@RequestBody UserDevice userDevice) {
        boolean success = userDeviceService.bindDevice(userDevice);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("设备已绑定或绑定失败");
        }
    }

    // 解除设备绑定
    @DeleteMapping
    public Result unbindDevice(@RequestParam Integer userId, @RequestParam Integer deviceId) {
        boolean success = userDeviceService.unbindDevice(userId, deviceId);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("解除绑定失败");
        }
    }

    // 检查设备是否已绑定
    @GetMapping("/check")
    public Result checkDeviceBound(@RequestParam Integer userId, @RequestParam Integer deviceId) {
        boolean isBound = userDeviceService.isDeviceBound(userId, deviceId);
        return Result.ok(isBound);
    }

    // 获取用户绑定的所有设备
    @GetMapping("/user/{userId}")
    public Result getUserDevices(@PathVariable Integer userId) {
        List<UserDevice> userDevices = userDeviceService.getUserDevices(userId);
        return Result.ok(userDevices);
    }

    // 获取绑定到设备的所有用户
    @GetMapping("/device/{deviceId}")
    public Result getDeviceUsers(@PathVariable Integer deviceId) {
        List<UserDevice> deviceUsers = userDeviceService.getDeviceUsers(deviceId);
        return Result.ok(deviceUsers);
    }

    // 解除用户的所有设备绑定
    @DeleteMapping("/user/{userId}")
    public Result unbindAllDevices(@PathVariable Integer userId) {
        boolean success = userDeviceService.unbindAllDevices(userId);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("解除所有绑定失败");
        }
    }

    // 解除设备的所有用户绑定
    @DeleteMapping("/device/{deviceId}")
    public Result unbindAllUsers(@PathVariable Integer deviceId) {
        boolean success = userDeviceService.unbindAllUsers(deviceId);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("解除所有用户绑定失败");
        }
    }
}