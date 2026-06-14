package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.dto.UserLoginDTO;
import com.group8.elderlycompanions.entity.User;
import com.group8.elderlycompanions.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/admin/user")
public class UserController {

    @Autowired
    private UserService userService;

    // 添加用户
    @PostMapping
    public Result addUser(@RequestBody User user) {
        boolean success = userService.addUser(user);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加用户失败");
        }
    }

    // 根据ID获取用户
    @GetMapping("/{id}")
    public Result getUserById(@PathVariable Integer id) {
        User user = userService.getUserById(id);
        if (user != null) {
            return Result.ok(user);
        } else {
            return Result.fail("用户不存在");
        }
    }

    // 更新用户
    @PutMapping
    public Result updateUser(@RequestBody User user) {
        boolean success = userService.updateUser(user);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新用户失败");
        }
    }

    // 删除用户
    @DeleteMapping("/{id}")
    public Result deleteUser(@PathVariable Integer id) {
        boolean success = userService.deleteUser(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除用户失败");
        }
    }

    // 获取所有用户
    @GetMapping
    public Result getAllUsers() {
        List<User> users = userService.getAllUsers();
        return Result.ok(users);
    }
}

@RestController
@RequestMapping("/user")
class UserClientController {

    @Autowired
    private UserService userService;

    // 用户登录
    @PostMapping("/login")
    public Result userLogin(@RequestBody User user) {
        UserLoginDTO userLoginDTO = userService.userLogin(user);
        if (userLoginDTO != null) {
            return Result.ok(userLoginDTO);
        } else {
            return Result.fail("手机号或密码错误");
        }
    }
}