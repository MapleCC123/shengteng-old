package com.group8.elderlycompanions.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class CallRecord {
    private Integer id;
    private Integer callerId;
    private Integer calleeId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Integer duration;
    private String recording;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}