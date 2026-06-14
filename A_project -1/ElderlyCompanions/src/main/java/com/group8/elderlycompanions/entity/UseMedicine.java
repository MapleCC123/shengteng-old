package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.time.LocalTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class UseMedicine {
    private Long id;
    private Long userId;
    private String medicine;
    private Double amount;
    private String unit;
    private LocalTime remindTime;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}