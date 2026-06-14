package com.group8.elderlycompanions.service;

import com.group8.elderlycompanions.entity.Contacts;

import java.util.List;

public interface ContactsService {
    boolean addContacts(Contacts contacts);
    Contacts getContactsById(Integer id);
    boolean updateContacts(Contacts contacts);
    boolean deleteContacts(Integer id);
    List<Contacts> getAllContacts();
    List<Contacts> getContactsByUserId(Integer userId);
    Contacts getPrimaryContactByUserId(Integer userId);
}