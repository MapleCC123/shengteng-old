package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Admin;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface AdminMapper {
    Admin getAdminByUserNameAndPassword(Admin  admin);
}
