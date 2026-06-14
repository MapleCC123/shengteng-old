package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.Device;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

@Mapper
public interface DeviceMapper {
    // 插入设备
    int insert(Device device);
    
    // 根据ID查询设备
    Device selectById(Integer id);
    
    // 根据ID更新设备
    int updateById(Device device);
    
    // 根据ID删除设备
    int deleteById(Integer id);
    
    // 查询所有设备
    List<Device> selectAll();
    
    // 根据用户名称查询设备
    List<Device> selectByUserName(String userName);
}