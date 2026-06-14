package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.HealthMonitorRecord;
import com.group8.elderlycompanions.service.HealthMonitorRecordService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/health-monitor-record")
public class HealthMonitorRecordController {

    @Autowired
    private HealthMonitorRecordService healthMonitorRecordService;

    // 添加健康监测记录
    @PostMapping
    public Result addHealthMonitorRecord(@RequestBody HealthMonitorRecord healthMonitorRecord) {
        boolean success = healthMonitorRecordService.addHealthMonitorRecord(healthMonitorRecord);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加健康监测记录失败");
        }
    }

    // 根据ID获取健康监测记录
    @GetMapping("/{id}")
    public Result getHealthMonitorRecordById(@PathVariable Integer id) {
        HealthMonitorRecord healthMonitorRecord = healthMonitorRecordService.getHealthMonitorRecordById(id);
        if (healthMonitorRecord != null) {
            return Result.ok(healthMonitorRecord);
        } else {
            return Result.fail("健康监测记录不存在");
        }
    }

    // 更新健康监测记录
    @PutMapping
    public Result updateHealthMonitorRecord(@RequestBody HealthMonitorRecord healthMonitorRecord) {
        boolean success = healthMonitorRecordService.updateHealthMonitorRecord(healthMonitorRecord);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新健康监测记录失败");
        }
    }

    // 删除健康监测记录
    @DeleteMapping("/{id}")
    public Result deleteHealthMonitorRecord(@PathVariable Integer id) {
        boolean success = healthMonitorRecordService.deleteHealthMonitorRecord(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除健康监测记录失败");
        }
    }

    // 获取所有健康监测记录
    @GetMapping
    public Result getAllHealthMonitorRecords() {
        List<HealthMonitorRecord> healthMonitorRecords = healthMonitorRecordService.getAllHealthMonitorRecords();
        return Result.ok(healthMonitorRecords);
    }

    // 根据用户ID获取健康监测记录
    @GetMapping("/user/{userId}")
    public Result getHealthMonitorRecordsByUserId(@PathVariable Integer userId) {
        List<HealthMonitorRecord> healthMonitorRecords = healthMonitorRecordService.getHealthMonitorRecordsByUserId(userId);
        return Result.ok(healthMonitorRecords);
    }

    // 根据监测类型获取健康监测记录
    @GetMapping("/type/{monitorType}")
    public Result getHealthMonitorRecordsByMonitorType(@PathVariable Integer monitorType) {
        List<HealthMonitorRecord> healthMonitorRecords = healthMonitorRecordService.getHealthMonitorRecordsByMonitorType(monitorType);
        return Result.ok(healthMonitorRecords);
    }

    // 根据数据源获取健康监测记录
    @GetMapping("/source/{source}")
    public Result getHealthMonitorRecordsBySource(@PathVariable Integer source) {
        List<HealthMonitorRecord> healthMonitorRecords = healthMonitorRecordService.getHealthMonitorRecordsBySource(source);
        return Result.ok(healthMonitorRecords);
    }
}