package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.Alarm;

import java.util.List;

public interface AlarmService {
    boolean addAlarm(Alarm alarm);
    Alarm getAlarmById(Integer id);
    boolean updateAlarm(Alarm alarm);
    boolean deleteAlarm(Integer id);
    List<Alarm> getAllAlarms();
    List<Alarm> getAlarmsByUserId(Integer userId);
    List<Alarm> getAlarmsByType(Integer type);
    List<Alarm> getAlarmsByState(Integer state);
}