package com.group8.elderlycompanions.controller;

import com.group8.elderlycompanions.dto.Result;
import com.group8.elderlycompanions.entity.Contacts;
import com.group8.elderlycompanions.service.ContactsService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/contacts")
public class ContactsController {

    @Autowired
    private ContactsService contactsService;

    // 添加联系人
    @PostMapping
    public Result addContacts(@RequestBody Contacts contacts) {
        boolean success = contactsService.addContacts(contacts);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("添加联系人失败");
        }
    }

    // 根据ID获取联系人
    @GetMapping("/{id}")
    public Result getContactsById(@PathVariable Integer id) {
        Contacts contacts = contactsService.getContactsById(id);
        if (contacts != null) {
            return Result.ok(contacts);
        } else {
            return Result.fail("联系人不存在");
        }
    }

    // 更新联系人
    @PutMapping
    public Result updateContacts(@RequestBody Contacts contacts) {
        boolean success = contactsService.updateContacts(contacts);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("更新联系人失败");
        }
    }

    // 删除联系人
    @DeleteMapping("/{id}")
    public Result deleteContacts(@PathVariable Integer id) {
        boolean success = contactsService.deleteContacts(id);
        if (success) {
            return Result.ok();
        } else {
            return Result.fail("删除联系人失败");
        }
    }

    // 获取所有联系人
    @GetMapping
    public Result getAllContacts() {
        List<Contacts> contacts = contactsService.getAllContacts();
        return Result.ok(contacts);
    }

    // 根据用户ID获取联系人
    @GetMapping("/user/{userId}")
    public Result getContactsByUserId(@PathVariable Integer userId) {
        List<Contacts> contacts = contactsService.getContactsByUserId(userId);
        return Result.ok(contacts);
    }

    // 获取用户的主要联系人
    @GetMapping("/primary/{userId}")
    public Result getPrimaryContactByUserId(@PathVariable Integer userId) {
        Contacts contacts = contactsService.getPrimaryContactByUserId(userId);
        if (contacts != null) {
            return Result.ok(contacts);
        } else {
            return Result.fail("主要联系人不存在");
        }
    }
}