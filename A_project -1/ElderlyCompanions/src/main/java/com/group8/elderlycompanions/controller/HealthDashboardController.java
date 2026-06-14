package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.HealthDashboard;
import com.group8.elderlycompanions.service.HealthDashboardService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/admin/health-dashboard")
public class HealthDashboardController {

    @Autowired
    private HealthDashboardService healthDashboardService;

    // 添加健康数据看板记录
    @PostMapping
    public Result addHealthDashboard(@RequestBody HealthDashboard healthDashboard) {
        boolean success = healthDashboardService.addHealthDashboard(healthDashboard);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加健康数据看板记录失败");
        }
    }

    // 根据ID获取健康数据看板记录
    @GetMapping("/{id}")
    public Result getHealthDashboardById(@PathVariable Long id) {
        HealthDashboard healthDashboard = healthDashboardService.getHealthDashboardById(id);
        if (healthDashboard != null) {
            return Result.ok(healthDashboard);
        } else {
            return Result.fail("健康数据看板记录不存在");
        }
    }

    // 更新健康数据看板记录
    @PutMapping
    public Result updateHealthDashboard(@RequestBody HealthDashboard healthDashboard) {
        boolean success = healthDashboardService.updateHealthDashboard(healthDashboard);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新健康数据看板记录失败");
        }
    }

    // 删除健康数据看板记录
    @DeleteMapping("/{id}")
    public Result deleteHealthDashboard(@PathVariable Long id) {
        boolean success = healthDashboardService.deleteHealthDashboard(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除健康数据看板记录失败");
        }
    }

    // 获取所有健康数据看板记录
    @GetMapping
    public Result getAllHealthDashboards() {
        List<HealthDashboard> healthDashboards = healthDashboardService.getAllHealthDashboards();
        return Result.ok(healthDashboards);
    }

    // 根据用户ID获取健康数据看板记录
    @GetMapping("/user/{userId}")
    public Result getHealthDashboardsByUserId(@PathVariable Long userId) {
        List<HealthDashboard> healthDashboards = healthDashboardService.getHealthDashboardsByUserId(userId);
        return Result.ok(healthDashboards);
    }

    // 根据记录日期获取健康数据看板记录
    @GetMapping("/date/{recordDate}")
    public Result getHealthDashboardsByRecordDate(@PathVariable LocalDate recordDate) {
        List<HealthDashboard> healthDashboards = healthDashboardService.getHealthDashboardsByRecordDate(recordDate);
        return Result.ok(healthDashboards);
    }

    // 根据健康状况获取健康数据看板记录
    @GetMapping("/health-status/{healthStatus}")
    public Result getHealthDashboardsByHealthStatus(@PathVariable String healthStatus) {
        List<HealthDashboard> healthDashboards = healthDashboardService.getHealthDashboardsByHealthStatus(healthStatus);
        return Result.ok(healthDashboards);
    }

    // 根据风险等级获取健康数据看板记录
    @GetMapping("/risk-level/{riskLevel}")
    public Result getHealthDashboardsByRiskLevel(@PathVariable String riskLevel) {
        List<HealthDashboard> healthDashboards = healthDashboardService.getHealthDashboardsByRiskLevel(riskLevel);
        return Result.ok(healthDashboards);
    }

    // 根据用户ID和记录日期获取健康数据看板记录
    @GetMapping("/user/{userId}/date/{recordDate}")
    public Result getHealthDashboardsByUserIdAndRecordDate(@PathVariable Long userId, @PathVariable LocalDate recordDate) {
        List<HealthDashboard> healthDashboards = healthDashboardService.getHealthDashboardsByUserIdAndRecordDate(userId, recordDate);
        return Result.ok(healthDashboards);
    }
}