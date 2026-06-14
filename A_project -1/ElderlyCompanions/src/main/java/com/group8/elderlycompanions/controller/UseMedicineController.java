package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.UseMedicine;
import com.group8.elderlycompanions.service.UseMedicineService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/use-medicine")
public class UseMedicineController {

    @Autowired
    private UseMedicineService useMedicineService;

    // 添加用药提醒
    @PostMapping
    public Result addUseMedicine(@RequestBody UseMedicine useMedicine) {
        boolean success = useMedicineService.addUseMedicine(useMedicine);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加用药提醒失败");
        }
    }

    // 根据ID获取用药提醒
    @GetMapping("/{id}")
    public Result getUseMedicineById(@PathVariable Long id) {
        UseMedicine useMedicine = useMedicineService.getUseMedicineById(id);
        if (useMedicine != null) {
            return Result.ok(useMedicine);
        } else {
            return Result.fail("用药提醒不存在");
        }
    }

    // 更新用药提醒
    @PutMapping
    public Result updateUseMedicine(@RequestBody UseMedicine useMedicine) {
        boolean success = useMedicineService.updateUseMedicine(useMedicine);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新用药提醒失败");
        }
    }

    // 删除用药提醒
    @DeleteMapping("/{id}")
    public Result deleteUseMedicine(@PathVariable Long id) {
        boolean success = useMedicineService.deleteUseMedicine(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除用药提醒失败");
        }
    }

    // 获取所有用药提醒
    @GetMapping
    public Result getAllUseMedicines() {
        List<UseMedicine> useMedicines = useMedicineService.getAllUseMedicines();
        return Result.ok(useMedicines);
    }

    // 根据用户ID获取用药提醒
    @GetMapping("/user/{userId}")
    public Result getUseMedicinesByUserId(@PathVariable Long userId) {
        List<UseMedicine> useMedicines = useMedicineService.getUseMedicinesByUserId(userId);
        return Result.ok(useMedicines);
    }

    // 获取所有启用的用药提醒
    @GetMapping("/enabled")
    public Result getEnabledUseMedicines() {
        List<UseMedicine> useMedicines = useMedicineService.getEnabledUseMedicines();
        return Result.ok(useMedicines);
    }
}