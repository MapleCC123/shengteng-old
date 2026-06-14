package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.Message;
import com.group8.elderlycompanions.mapper.MessageMapper;
import com.group8.elderlycompanions.service.MessageService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class MessageServiceImpl implements MessageService {

    @Autowired
    private MessageMapper messageMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String MESSAGE_LIST_KEY = "messageList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addMessage(Message message) {
        // 设置创建时间和更新时间
        message.setCreateTime(LocalDateTime.now());
        message.setUpdateTime(LocalDateTime.now());
        boolean success = messageMapper.insert(message) > 0;
        if (success) {
            // 清除消息列表缓存
            redisUtil.delete(MESSAGE_LIST_KEY);
        }
        return success;
    }

    @Override
    public Message getMessageById(Integer id) {
        return messageMapper.selectById(id);
    }

    @Override
    public boolean updateMessage(Message message) {
        // 更新时间
        message.setUpdateTime(LocalDateTime.now());
        boolean success = messageMapper.updateById(message) > 0;
        if (success) {
            // 清除消息列表缓存
            redisUtil.delete(MESSAGE_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteMessage(Integer id) {
        boolean success = messageMapper.deleteById(id) > 0;
        if (success) {
            // 清除消息列表缓存
            redisUtil.delete(MESSAGE_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<Message> getAllMessages() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(MESSAGE_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, Message.class);
        }
        
        // 缓存不存在，从数据库查询
        List<Message> messages = messageMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(messages);
        redisUtil.set(MESSAGE_LIST_KEY, json, CACHE_EXPIRE);
        
        return messages;
    }

    @Override
    public List<Message> getMessagesByUserId(Integer userId) {
        return messageMapper.selectByUserId(userId);
    }

    @Override
    public List<Message> getMessagesByType(Integer type) {
        return messageMapper.selectByType(type);
    }

    @Override
    public List<Message> getMessagesByStatus(Integer status) {
        return messageMapper.selectByStatus(status);
    }
}