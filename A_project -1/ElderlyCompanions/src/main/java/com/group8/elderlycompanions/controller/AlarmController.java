package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Alarm;
import com.group8.elderlycompanions.service.AlarmService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/alarm")
public class AlarmController {

    @Autowired
    private AlarmService alarmService;

    // 添加报警
    @PostMapping
    public Result addAlarm(@RequestBody Alarm alarm) {
        boolean success = alarmService.addAlarm(alarm);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加报警失败");
        }
    }

    // 根据ID获取报警
    @GetMapping("/{id}")
    public Result getAlarmById(@PathVariable Integer id) {
        Alarm alarm = alarmService.getAlarmById(id);
        if (alarm != null) {
            return Result.ok(alarm);
        } else {
            return Result.fail("报警不存在");
        }
    }

    // 更新报警
    @PutMapping
    public Result updateAlarm(@RequestBody Alarm alarm) {
        boolean success = alarmService.updateAlarm(alarm);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新报警失败");
        }
    }

    // 删除报警
    @DeleteMapping("/{id}")
    public Result deleteAlarm(@PathVariable Integer id) {
        boolean success = alarmService.deleteAlarm(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除报警失败");
        }
    }

    // 获取所有报警
    @GetMapping
    public Result getAllAlarms() {
        List<Alarm> alarms = alarmService.getAllAlarms();
        return Result.ok(alarms);
    }

    // 根据用户ID获取报警
    @GetMapping("/user/{userId}")
    public Result getAlarmsByUserId(@PathVariable Integer userId) {
        List<Alarm> alarms = alarmService.getAlarmsByUserId(userId);
        return Result.ok(alarms);
    }

    // 根据类型获取报警
    @GetMapping("/type/{type}")
    public Result getAlarmsByType(@PathVariable Integer type) {
        List<Alarm> alarms = alarmService.getAlarmsByType(type);
        return Result.ok(alarms);
    }

    // 根据状态获取报警
    @GetMapping("/state/{state}")
    public Result getAlarmsByState(@PathVariable Integer state) {
        List<Alarm> alarms = alarmService.getAlarmsByState(state);
        return Result.ok(alarms);
    }
}