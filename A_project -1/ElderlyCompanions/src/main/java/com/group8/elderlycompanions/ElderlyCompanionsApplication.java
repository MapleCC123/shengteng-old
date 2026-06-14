package com.group8.elderlycompanions;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@MapperScan(basePackages = "com.group8.elderlycompanions.mapper")
public class ElderlyCompanionsApplication {

    public static void main(String[] args) {
        SpringApplication.run(ElderlyCompanionsApplication.class, args);
    }

}
