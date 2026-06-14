package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.CallRecord;

import java.util.List;

public interface CallRecordService {
    boolean addCallRecord(CallRecord callRecord);
    CallRecord getCallRecordById(Integer id);
    boolean updateCallRecord(CallRecord callRecord);
    boolean deleteCallRecord(Integer id);
    List<CallRecord> getAllCallRecords();
    List<CallRecord> getCallRecordsByCallerId(Integer callerId);
    List<CallRecord> getCallRecordsByCalleeId(Integer calleeId);
}