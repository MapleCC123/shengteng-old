package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Enviroment;

import java.util.List;

public interface EnviromentMapper {
    int insert(Enviroment enviroment);
    Enviroment selectById(Integer id);
    int updateById(Enviroment enviroment);
    int deleteById(Integer id);
    List<Enviroment> selectAll();
    List<Enviroment> selectByUserId(Integer userId);
}