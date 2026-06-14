package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class LoginFail {
    private Integer id;
    private Integer userId;
    private String ip;
    private LocalDateTime failTime;
    private String deviceInfo;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}