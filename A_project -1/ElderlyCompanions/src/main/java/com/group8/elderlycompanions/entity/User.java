package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class User {
    private Integer id;
    private String phone;
    private String fullName;
    private String nickName;
    private String password;
    private String icon;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
    private Integer state;
}