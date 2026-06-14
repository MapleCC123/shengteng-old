package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.UseMedicine;

import java.util.List;

public interface UseMedicineService {
    boolean addUseMedicine(UseMedicine useMedicine);
    UseMedicine getUseMedicineById(Long id);
    boolean updateUseMedicine(UseMedicine useMedicine);
    boolean deleteUseMedicine(Long id);
    List<UseMedicine> getAllUseMedicines();
    List<UseMedicine> getUseMedicinesByUserId(Long userId);
    List<UseMedicine> getEnabledUseMedicines();
}