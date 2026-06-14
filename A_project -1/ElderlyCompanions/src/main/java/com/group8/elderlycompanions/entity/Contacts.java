package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class Contacts {
    private Integer id;
    private Integer userId;
    private String name;
    private String phone;
    private String relationship;
    private Integer isPrimary;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}