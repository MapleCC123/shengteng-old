package com.group8.elderlycompanions.mapper;

import com.group8.elderlycompanions.entity.CallRecord;

import java.util.List;

public interface CallRecordMapper {
    int insert(CallRecord callRecord);
    CallRecord selectById(Integer id);
    int updateById(CallRecord callRecord);
    int deleteById(Integer id);
    List<CallRecord> selectAll();
    List<CallRecord> selectByCallerId(Integer callerId);
    List<CallRecord> selectByCalleeId(Integer calleeId);
}