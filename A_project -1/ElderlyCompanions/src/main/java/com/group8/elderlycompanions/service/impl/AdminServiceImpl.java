package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.config.JwtUtil;
import com.group8.elderlycompanions.dto.AdminLoginDTO;
import com.group8.elderlycompanions.entity.Admin;
import com.group8.elderlycompanions.mapper.AdminMapper;
import com.group8.elderlycompanions.service.AdminService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class AdminServiceImpl implements AdminService {

    @Autowired
    private AdminMapper adminMapper;
    
    @Autowired
    private JwtUtil jwtUtil;
    
    @Override
    public AdminLoginDTO adminLogin(Admin admin) {
        //查询
        Admin loginAdmin = adminMapper.getAdminByUserNameAndPassword(admin);
        
        //判断
        if (loginAdmin != null) {
            //登录成功，创建并返回AdminLoginDTO对象
            AdminLoginDTO adminLoginDTO = new AdminLoginDTO();
            adminLoginDTO.setUsername(loginAdmin.getUsername());
            // 生成JWT令牌
            String token = jwtUtil.generateToken(loginAdmin.getUsername());
            adminLoginDTO.setToken(token);
            return adminLoginDTO;
        }
        
        //登录失败，返回null
        return null;
    }
}
