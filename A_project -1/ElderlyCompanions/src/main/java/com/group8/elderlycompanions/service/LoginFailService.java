package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.LoginFail;

import java.util.List;

public interface LoginFailService {
    boolean addLoginFail(LoginFail loginFail);
    LoginFail getLoginFailById(Integer id);
    boolean updateLoginFail(LoginFail loginFail);
    boolean deleteLoginFail(Integer id);
    List<LoginFail> getAllLoginFails();
    List<LoginFail> getLoginFailsByUserId(Integer userId);
    List<LoginFail> getLoginFailsByIp(String ip);
    int getFailCountByIp(String ip);
}