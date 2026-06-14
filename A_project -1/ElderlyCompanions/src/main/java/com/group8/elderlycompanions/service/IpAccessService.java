package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.IpAccess;

import java.util.List;

public interface IpAccessService {
    boolean addIpAccess(IpAccess ipAccess);
    IpAccess getIpAccessById(Integer id);
    boolean updateIpAccess(IpAccess ipAccess);
    boolean deleteIpAccess(Integer id);
    List<IpAccess> getAllIpAccesses();
    List<IpAccess> getIpAccessesByType(Integer type);
    boolean isIpAllowed(String ip);
}