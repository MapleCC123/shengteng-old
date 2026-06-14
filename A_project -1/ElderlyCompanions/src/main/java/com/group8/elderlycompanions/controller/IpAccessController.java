package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.IpAccess;
import com.group8.elderlycompanions.service.IpAccessService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/ip-access")
public class IpAccessController {

    @Autowired
    private IpAccessService ipAccessService;

    // 添加IP访问记录
    @PostMapping
    public Result addIpAccess(@RequestBody IpAccess ipAccess) {
        boolean success = ipAccessService.addIpAccess(ipAccess);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加IP访问记录失败");
        }
    }

    // 根据ID获取IP访问记录
    @GetMapping("/{id}")
    public Result getIpAccessById(@PathVariable Integer id) {
        IpAccess ipAccess = ipAccessService.getIpAccessById(id);
        if (ipAccess != null) {
            return Result.ok(ipAccess);
        } else {
            return Result.fail("IP访问记录不存在");
        }
    }

    // 更新IP访问记录
    @PutMapping
    public Result updateIpAccess(@RequestBody IpAccess ipAccess) {
        boolean success = ipAccessService.updateIpAccess(ipAccess);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新IP访问记录失败");
        }
    }

    // 删除IP访问记录
    @DeleteMapping("/{id}")
    public Result deleteIpAccess(@PathVariable Integer id) {
        boolean success = ipAccessService.deleteIpAccess(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除IP访问记录失败");
        }
    }

    // 获取所有IP访问记录
    @GetMapping
    public Result getAllIpAccesses() {
        List<IpAccess> ipAccesses = ipAccessService.getAllIpAccesses();
        return Result.ok(ipAccesses);
    }

    // 根据类型获取IP访问记录
    @GetMapping("/type/{type}")
    public Result getIpAccessesByType(@PathVariable Integer type) {
        List<IpAccess> ipAccesses = ipAccessService.getIpAccessesByType(type);
        return Result.ok(ipAccesses);
    }

    // 检查IP是否允许访问
    @GetMapping("/check/{ip}")
    public Result checkIpAccess(@PathVariable String ip) {
        boolean isAllowed = ipAccessService.isIpAllowed(ip);
        return Result.ok(isAllowed);
    }
}