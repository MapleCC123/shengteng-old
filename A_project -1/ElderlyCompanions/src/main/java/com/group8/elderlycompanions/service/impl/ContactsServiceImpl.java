package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.Contacts;
import com.group8.elderlycompanions.mapper.ContactsMapper;
import com.group8.elderlycompanions.service.ContactsService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class ContactsServiceImpl implements ContactsService {

    @Autowired
    private ContactsMapper contactsMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String CONTACTS_LIST_KEY = "contactsList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addContacts(Contacts contacts) {
        // 设置创建时间和更新时间
        contacts.setCreateTime(LocalDateTime.now());
        contacts.setUpdateTime(LocalDateTime.now());
        boolean success = contactsMapper.insert(contacts) > 0;
        if (success) {
            // 清除联系人列表缓存
            redisUtil.delete(CONTACTS_LIST_KEY);
        }
        return success;
    }

    @Override
    public Contacts getContactsById(Integer id) {
        return contactsMapper.selectById(id);
    }

    @Override
    public boolean updateContacts(Contacts contacts) {
        // 更新时间
        contacts.setUpdateTime(LocalDateTime.now());
        boolean success = contactsMapper.updateById(contacts) > 0;
        if (success) {
            // 清除联系人列表缓存
            redisUtil.delete(CONTACTS_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteContacts(Integer id) {
        boolean success = contactsMapper.deleteById(id) > 0;
        if (success) {
            // 清除联系人列表缓存
            redisUtil.delete(CONTACTS_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<Contacts> getAllContacts() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(CONTACTS_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, Contacts.class);
        }
        
        // 缓存不存在，从数据库查询
        List<Contacts> contacts = contactsMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(contacts);
        redisUtil.set(CONTACTS_LIST_KEY, json, CACHE_EXPIRE);
        
        return contacts;
    }

    @Override
    public List<Contacts> getContactsByUserId(Integer userId) {
        return contactsMapper.selectByUserId(userId);
    }

    @Override
    public Contacts getPrimaryContactByUserId(Integer userId) {
        return contactsMapper.selectPrimaryByUserId(userId);
    }
}