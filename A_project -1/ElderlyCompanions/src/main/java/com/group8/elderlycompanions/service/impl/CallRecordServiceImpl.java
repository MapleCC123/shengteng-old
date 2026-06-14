package com.group8.elderlycompanions.service.impl;

import com.group8.elderlycompanions.entity.CallRecord;
import com.group8.elderlycompanions.mapper.CallRecordMapper;
import com.group8.elderlycompanions.service.CallRecordService;
import com.group8.elderlycompanions.utils.JsonUtil;
import com.group8.elderlycompanions.utils.RedisUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class CallRecordServiceImpl implements CallRecordService {

    @Autowired
    private CallRecordMapper callRecordMapper;
    
    @Autowired
    private RedisUtil redisUtil;
    
    private static final String CALL_RECORD_LIST_KEY = "callRecordList";
    private static final long CACHE_EXPIRE = 300; // 缓存过期时间，5分钟

    @Override
    public boolean addCallRecord(CallRecord callRecord) {
        // 设置创建时间和更新时间
        callRecord.setCreateTime(LocalDateTime.now());
        callRecord.setUpdateTime(LocalDateTime.now());
        boolean success = callRecordMapper.insert(callRecord) > 0;
        if (success) {
            // 清除通话记录列表缓存
            redisUtil.delete(CALL_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public CallRecord getCallRecordById(Integer id) {
        return callRecordMapper.selectById(id);
    }

    @Override
    public boolean updateCallRecord(CallRecord callRecord) {
        // 更新时间
        callRecord.setUpdateTime(LocalDateTime.now());
        boolean success = callRecordMapper.updateById(callRecord) > 0;
        if (success) {
            // 清除通话记录列表缓存
            redisUtil.delete(CALL_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public boolean deleteCallRecord(Integer id) {
        boolean success = callRecordMapper.deleteById(id) > 0;
        if (success) {
            // 清除通话记录列表缓存
            redisUtil.delete(CALL_RECORD_LIST_KEY);
        }
        return success;
    }

    @Override
    public List<CallRecord> getAllCallRecords() {
        // 先从缓存中获取
        String cachedJson = redisUtil.get(CALL_RECORD_LIST_KEY);
        if (cachedJson != null) {
            // 缓存存在，反序列化返回
            return JsonUtil.fromJsonList(cachedJson, CallRecord.class);
        }
        
        // 缓存不存在，从数据库查询
        List<CallRecord> callRecords = callRecordMapper.selectAll();
        
        // 序列化并存入缓存
        String json = JsonUtil.toJson(callRecords);
        redisUtil.set(CALL_RECORD_LIST_KEY, json, CACHE_EXPIRE);
        
        return callRecords;
    }

    @Override
    public List<CallRecord> getCallRecordsByCallerId(Integer callerId) {
        return callRecordMapper.selectByCallerId(callerId);
    }

    @Override
    public List<CallRecord> getCallRecordsByCalleeId(Integer calleeId) {
        return callRecordMapper.selectByCalleeId(calleeId);
    }
}