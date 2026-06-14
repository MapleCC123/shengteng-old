package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.CallRecord;
import com.group8.elderlycompanions.service.CallRecordService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/call-record")
public class CallRecordController {

    @Autowired
    private CallRecordService callRecordService;

    // 添加通话记录
    @PostMapping
    public Result addCallRecord(@RequestBody CallRecord callRecord) {
        boolean success = callRecordService.addCallRecord(callRecord);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加通话记录失败");
        }
    }

    // 根据ID获取通话记录
    @GetMapping("/{id}")
    public Result getCallRecordById(@PathVariable Integer id) {
        CallRecord callRecord = callRecordService.getCallRecordById(id);
        if (callRecord != null) {
            return Result.ok(callRecord);
        } else {
            return Result.fail("通话记录不存在");
        }
    }

    // 更新通话记录
    @PutMapping
    public Result updateCallRecord(@RequestBody CallRecord callRecord) {
        boolean success = callRecordService.updateCallRecord(callRecord);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新通话记录失败");
        }
    }

    // 删除通话记录
    @DeleteMapping("/{id}")
    public Result deleteCallRecord(@PathVariable Integer id) {
        boolean success = callRecordService.deleteCallRecord(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除通话记录失败");
        }
    }

    // 获取所有通话记录
    @GetMapping
    public Result getAllCallRecords() {
        List<CallRecord> callRecords = callRecordService.getAllCallRecords();
        return Result.ok(callRecords);
    }

    // 根据主叫ID获取通话记录
    @GetMapping("/caller/{callerId}")
    public Result getCallRecordsByCallerId(@PathVariable Integer callerId) {
        List<CallRecord> callRecords = callRecordService.getCallRecordsByCallerId(callerId);
        return Result.ok(callRecords);
    }

    // 根据被叫ID获取通话记录
    @GetMapping("/callee/{calleeId}")
    public Result getCallRecordsByCalleeId(@PathVariable Integer calleeId) {
        List<CallRecord> callRecords = callRecordService.getCallRecordsByCalleeId(calleeId);
        return Result.ok(callRecords);
    }
}