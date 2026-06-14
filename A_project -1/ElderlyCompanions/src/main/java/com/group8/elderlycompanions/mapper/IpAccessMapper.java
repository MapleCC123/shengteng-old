package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.IpAccess;

import java.util.List;

public interface IpAccessMapper {
    int insert(IpAccess ipAccess);
    IpAccess selectById(Integer id);
    int updateById(IpAccess ipAccess);
    int deleteById(Integer id);
    List<IpAccess> selectAll();
    List<IpAccess> selectByType(Integer type);
    IpAccess selectByIp(String ip);
}