package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.Message;

import java.util.List;

public interface MessageService {
    boolean addMessage(Message message);
    Message getMessageById(Integer id);
    boolean updateMessage(Message message);
    boolean deleteMessage(Integer id);
    List<Message> getAllMessages();
    List<Message> getMessagesByUserId(Integer userId);
    List<Message> getMessagesByType(Integer type);
    List<Message> getMessagesByStatus(Integer status);
}