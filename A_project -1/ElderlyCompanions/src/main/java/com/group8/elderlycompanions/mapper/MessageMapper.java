package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Message;

import java.util.List;

public interface MessageMapper {
    int insert(Message message);
    Message selectById(Integer id);
    int updateById(Message message);
    int deleteById(Integer id);
    List<Message> selectAll();
    List<Message> selectByUserId(Integer userId);
    List<Message> selectByType(Integer type);
    List<Message> selectByStatus(Integer status);
}