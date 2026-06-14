package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.LoginFail;

import java.util.List;

public interface LoginFailMapper {
    int insert(LoginFail loginFail);
    LoginFail selectById(Integer id);
    int updateById(LoginFail loginFail);
    int deleteById(Integer id);
    List<LoginFail> selectAll();
    List<LoginFail> selectByUserId(Integer userId);
    List<LoginFail> selectByIp(String ip);
    int countByIp(String ip);
}