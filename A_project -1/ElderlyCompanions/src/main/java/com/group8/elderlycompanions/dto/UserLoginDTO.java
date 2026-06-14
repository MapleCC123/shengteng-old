package com.group8.elderlycompanions.dto;

import lombok.Data;

@Data
public class UserLoginDTO {
    private String phone;
    private String fullName;
    private String token;
}