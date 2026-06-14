package com.group8.elderlycompanions;

import com.group8.elderlycompanions.utils.RedisUtil;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class ElderlyCompanionsApplicationTests {

    @Autowired
    private RedisUtil redisUtil;

    @Test
    void contextLoads() {
    }

    @Test
    void clearAllCaches() {
        // 清空整个Redis库
        redisUtil.flushAll();
        System.out.println("All caches have been cleared.");
    }

}
