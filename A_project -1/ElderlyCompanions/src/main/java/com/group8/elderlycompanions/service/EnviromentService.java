package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.Enviroment;

import java.util.List;

public interface EnviromentService {
    boolean addEnviroment(Enviroment enviroment);
    Enviroment getEnviromentById(Integer id);
    boolean updateEnviroment(Enviroment enviroment);
    boolean deleteEnviroment(Integer id);
    List<Enviroment> getAllEnviroments();
    List<Enviroment> getEnviromentsByUserId(Integer userId);
}