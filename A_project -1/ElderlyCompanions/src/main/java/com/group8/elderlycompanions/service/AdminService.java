package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.dto.AdminLoginDTO;
import com.group8.elderlycompanions.entity.Admin;

public interface AdminService {
    AdminLoginDTO adminLogin(Admin admin);
}
