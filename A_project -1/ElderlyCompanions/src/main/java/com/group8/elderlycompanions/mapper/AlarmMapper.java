package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Alarm;

import java.util.List;

public interface AlarmMapper {
    int insert(Alarm alarm);
    Alarm selectById(Integer id);
    int updateById(Alarm alarm);
    int deleteById(Integer id);
    List<Alarm> selectAll();
    List<Alarm> selectByUserId(Integer userId);
    List<Alarm> selectByType(Integer type);
    List<Alarm> selectByState(Integer state);
}