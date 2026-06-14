package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Enviroment;
import com.group8.elderlycompanions.service.EnviromentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/enviroment")
public class EnviromentController {

    @Autowired
    private EnviromentService enviromentService;

    // 添加环境记录
    @PostMapping
    public Result addEnviroment(@RequestBody Enviroment enviroment) {
        boolean success = enviromentService.addEnviroment(enviroment);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加环境记录失败");
        }
    }

    // 根据ID获取环境记录
    @GetMapping("/{id}")
    public Result getEnviromentById(@PathVariable Integer id) {
        Enviroment enviroment = enviromentService.getEnviromentById(id);
        if (enviroment != null) {
            return Result.ok(enviroment);
        } else {
            return Result.fail("环境记录不存在");
        }
    }

    // 更新环境记录
    @PutMapping
    public Result updateEnviroment(@RequestBody Enviroment enviroment) {
        boolean success = enviromentService.updateEnviroment(enviroment);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新环境记录失败");
        }
    }

    // 删除环境记录
    @DeleteMapping("/{id}")
    public Result deleteEnviroment(@PathVariable Integer id) {
        boolean success = enviromentService.deleteEnviroment(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除环境记录失败");
        }
    }

    // 获取所有环境记录
    @GetMapping
    public Result getAllEnviroments() {
        List<Enviroment> enviroments = enviromentService.getAllEnviroments();
        return Result.ok(enviroments);
    }

    // 根据用户ID获取环境记录
    @GetMapping("/user/{userId}")
    public Result getEnviromentsByUserId(@PathVariable Integer userId) {
        List<Enviroment> enviroments = enviromentService.getEnviromentsByUserId(userId);
        return Result.ok(enviroments);
    }
}