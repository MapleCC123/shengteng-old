package com.group8.elderlycompanions.controller;


import com.group8.elderlycompanions.dto.AdminLoginDTO;
import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Admin;
import com.group8.elderlycompanions.service.AdminService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/admin")
public class AdminController {

    @Autowired
    private AdminService adminService;
    @PostMapping("/login")
    public Result login(@RequestBody Admin admin) {
        AdminLoginDTO adminLogin = adminService.adminLogin(admin);
        if (adminLogin == null) {
            return Result.fail("用户名或密码错误");
        }
        return Result.ok(adminLogin);
    }

}
