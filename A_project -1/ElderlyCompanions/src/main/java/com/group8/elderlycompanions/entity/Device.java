package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class Device {
    private Integer id;
    private String deviceNo;
    private String deviceName;
    private String userName;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
    private Integer state;
}