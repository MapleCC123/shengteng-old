package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.LoginFail;
import com.group8.elderlycompanions.service.LoginFailService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/login-fail")
public class LoginFailController {

    @Autowired
    private LoginFailService loginFailService;

    // 添加登录失败记录
    @PostMapping
    public Result addLoginFail(@RequestBody LoginFail loginFail) {
        boolean success = loginFailService.addLoginFail(loginFail);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加登录失败记录失败");
        }
    }

    // 根据ID获取登录失败记录
    @GetMapping("/{id}")
    public Result getLoginFailById(@PathVariable Integer id) {
        LoginFail loginFail = loginFailService.getLoginFailById(id);
        if (loginFail != null) {
            return Result.ok(loginFail);
        } else {
            return Result.fail("登录失败记录不存在");
        }
    }

    // 更新登录失败记录
    @PutMapping
    public Result updateLoginFail(@RequestBody LoginFail loginFail) {
        boolean success = loginFailService.updateLoginFail(loginFail);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新登录失败记录失败");
        }
    }

    // 删除登录失败记录
    @DeleteMapping("/{id}")
    public Result deleteLoginFail(@PathVariable Integer id) {
        boolean success = loginFailService.deleteLoginFail(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除登录失败记录失败");
        }
    }

    // 获取所有登录失败记录
    @GetMapping
    public Result getAllLoginFails() {
        List<LoginFail> loginFails = loginFailService.getAllLoginFails();
        return Result.ok(loginFails);
    }

    // 根据用户ID获取登录失败记录
    @GetMapping("/user/{userId}")
    public Result getLoginFailsByUserId(@PathVariable Integer userId) {
        List<LoginFail> loginFails = loginFailService.getLoginFailsByUserId(userId);
        return Result.ok(loginFails);
    }

    // 根据IP获取登录失败记录
    @GetMapping("/ip/{ip}")
    public Result getLoginFailsByIp(@PathVariable String ip) {
        List<LoginFail> loginFails = loginFailService.getLoginFailsByIp(ip);
        return Result.ok(loginFails);
    }

    // 获取IP登录失败次数
    @GetMapping("/count/{ip}")
    public Result getFailCountByIp(@PathVariable String ip) {
        int count = loginFailService.getFailCountByIp(ip);
        return Result.ok(count);
    }
}