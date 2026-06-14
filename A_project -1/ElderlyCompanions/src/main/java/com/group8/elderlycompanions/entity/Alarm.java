package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class Alarm {
    private Integer id;
    private Integer userId;
    private Integer type;
    private String video;
    private Integer state;
    private LocalDateTime alarmTime;
    private LocalDateTime processTime;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}