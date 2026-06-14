package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.UseMedicine;

import java.util.List;

public interface UseMedicineMapper {
    int insert(UseMedicine useMedicine);
    UseMedicine selectById(Long id);
    int updateById(UseMedicine useMedicine);
    int deleteById(Long id);
    List<UseMedicine> selectAll();
    List<UseMedicine> selectByUserId(Long userId);
    List<UseMedicine> selectEnabled();
}