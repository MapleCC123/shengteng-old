package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Message;
import com.group8.elderlycompanions.service.MessageService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/message")
public class MessageController {

    @Autowired
    private MessageService messageService;

    // 添加消息
    @PostMapping
    public Result addMessage(@RequestBody Message message) {
        boolean success = messageService.addMessage(message);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加消息失败");
        }
    }

    // 根据ID获取消息
    @GetMapping("/{id}")
    public Result getMessageById(@PathVariable Integer id) {
        Message message = messageService.getMessageById(id);
        if (message != null) {
            return Result.ok(message);
        } else {
            return Result.fail("消息不存在");
        }
    }

    // 更新消息
    @PutMapping
    public Result updateMessage(@RequestBody Message message) {
        boolean success = messageService.updateMessage(message);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新消息失败");
        }
    }

    // 删除消息
    @DeleteMapping("/{id}")
    public Result deleteMessage(@PathVariable Integer id) {
        boolean success = messageService.deleteMessage(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除消息失败");
        }
    }

    // 获取所有消息
    @GetMapping
    public Result getAllMessages() {
        List<Message> messages = messageService.getAllMessages();
        return Result.ok(messages);
    }

    // 根据用户ID获取消息
    @GetMapping("/user/{userId}")
    public Result getMessagesByUserId(@PathVariable Integer userId) {
        List<Message> messages = messageService.getMessagesByUserId(userId);
        return Result.ok(messages);
    }

    // 根据类型获取消息
    @GetMapping("/type/{type}")
    public Result getMessagesByType(@PathVariable Integer type) {
        List<Message> messages = messageService.getMessagesByType(type);
        return Result.ok(messages);
    }

    // 根据状态获取消息
    @GetMapping("/status/{status}")
    public Result getMessagesByStatus(@PathVariable Integer status) {
        List<Message> messages = messageService.getMessagesByStatus(status);
        return Result.ok(messages);
    }
}