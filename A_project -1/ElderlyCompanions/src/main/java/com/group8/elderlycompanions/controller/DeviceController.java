package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Device;
import com.group8.elderlycompanions.service.DeviceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("admin/device")
public class DeviceController {

    @Autowired
    private DeviceService deviceService;

    // 添加设备
    @PostMapping
    public Result addDevice(@RequestBody Device device) {
        boolean success = deviceService.addDevice(device);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加设备失败");
        }
    }

    // 根据ID获取设备
    @GetMapping("/{id}")
    public Result getDeviceById(@PathVariable Integer id) {
        Device device = deviceService.getDeviceById(id);
        if (device != null) {
            return Result.ok(device);
        } else {
            return Result.fail("设备不存在");
        }
    }

    // 更新设备
    @PutMapping
    public Result updateDevice(@RequestBody Device device) {
        boolean success = deviceService.updateDevice(device);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新设备失败");
        }
    }

    // 删除设备
    @DeleteMapping("/{id}")
    public Result deleteDevice(@PathVariable Integer id) {
        boolean success = deviceService.deleteDevice(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除设备失败");
        }
    }

    // 获取所有设备
    @GetMapping
    public Result getAllDevices() {
        List<Device> devices = deviceService.getAllDevices();
        return Result.ok(devices);
    }

    // 根据用户名称获取设备
    @GetMapping("/user/{userName}")
    public Result getDevicesByUserName(@PathVariable String userName) {
        List<Device> devices = deviceService.getDevicesByUserName(userName);
        return Result.ok(devices);
    }
}