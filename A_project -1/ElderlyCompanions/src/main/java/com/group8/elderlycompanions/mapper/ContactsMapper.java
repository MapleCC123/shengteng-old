package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Contacts;

import java.util.List;

public interface ContactsMapper {
    int insert(Contacts contacts);
    Contacts selectById(Integer id);
    int updateById(Contacts contacts);
    int deleteById(Integer id);
    List<Contacts> selectAll();
    List<Contacts> selectByUserId(Integer userId);
    Contacts selectPrimaryByUserId(Integer userId);
}