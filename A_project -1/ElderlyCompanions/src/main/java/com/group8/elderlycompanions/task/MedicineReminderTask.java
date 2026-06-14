package com.group8.elderlycompanions.task;

import com.group8.elderlycompanions.entity.UseMedicine;
import com.group8.elderlycompanions.mapper.UseMedicineMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

@Component
public class MedicineReminderTask {

    @Autowired
    private UseMedicineMapper useMedicineMapper;

    private final ExecutorService executorService = Executors.newFixedThreadPool(10);

    // 每分钟执行一次检查
    @Scheduled(cron = "0 * * * * ?")
    public void checkMedicineReminders() {
        try {
            // 获取当前时间
            LocalTime currentTime = LocalTime.now();
            DateTimeFormatter formatter = DateTimeFormatter.ofPattern("HH:mm");
            String currentTimeStr = currentTime.format(formatter);

            // 输出当前时间
            System.out.println("进行用药提醒检测，当前时间：" + currentTimeStr);

            // 查询所有用药记录
            List<UseMedicine> medicines = useMedicineMapper.selectAll();

            // 输出查询到的记录数
            System.out.println("查询到的用药记录数：" + medicines.size());

            // 标记是否有提醒
            boolean hasReminder = false;

            // 遍历检查需要提醒的用药记录
            for (UseMedicine medicine : medicines) {
                // 输出每条记录的信息
                System.out.println("检查用药记录：ID=" + medicine.getId() + ", 药品=" + medicine.getMedicine() + ", 提醒时间=" + (medicine.getRemindTime() != null ? medicine.getRemindTime().format(formatter) : "null"));
                
                // 检查remindTime是否为null
                if (medicine.getRemindTime() != null) {
                    // 计算当前时间和提醒时间的差值（分钟）
                    long minutesDiff = medicine.getRemindTime().until(currentTime, java.time.temporal.ChronoUnit.MINUTES);
                    System.out.println("当前时间：" + currentTimeStr + "，提醒时间：" + medicine.getRemindTime().format(formatter) + "，时间差（分钟）：" + minutesDiff);
                    
                    // 当前时间大于提醒时间，且差距小于1分钟时，进行提醒
                    if (minutesDiff >= 0 && minutesDiff < 1) {
                        // 异步发送提醒消息
                        System.out.println("发送提醒：" + medicine.getMedicine());
                        executorService.submit(() -> sendReminder(medicine));
                        hasReminder = true;
                    }
                } else {
                    System.out.println("提醒时间为null，跳过");
                }
            }

            // 输出日志：进行了一次用药提醒检测，当前没有提醒
            if (!hasReminder) {
                System.out.println("进行了一次用药提醒检测，当前没有提醒");
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private void sendReminder(UseMedicine medicine) {
        try {
            // 固定端口5002
            int port = 5002;
            String url = "http://localhost:" + port + "/reminder";

            // 构建提醒消息：药名+数量+单位
            String message = String.format("%s %s%s", 
                medicine.getMedicine(), medicine.getAmount(), medicine.getUnit());

            // 构建JSON请求体
            String jsonInputString = "{\"userId\": \"" + medicine.getUserId() + "\", \"message\": \"" + message + "\"}";

            // 在控制台显示发送的信息
            System.out.println("发送提醒：" + jsonInputString);

            // 发送HTTP请求到终端
            java.net.HttpURLConnection connection = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            connection.setRequestMethod("POST");
            connection.setRequestProperty("Content-Type", "application/json");
            connection.setDoOutput(true);

            // 发送请求
            try (java.io.OutputStream os = connection.getOutputStream()) {
                byte[] input = jsonInputString.getBytes("utf-8");
                os.write(input, 0, input.length);
            }

            // 读取响应
            try (java.io.BufferedReader br = new java.io.BufferedReader(
                new java.io.InputStreamReader(connection.getInputStream(), "utf-8"))) {
                StringBuilder response = new StringBuilder();
                String responseLine = null;
                while ((responseLine = br.readLine()) != null) {
                    response.append(responseLine.trim());
                }
                System.out.println("提醒发送成功：" + response.toString());
            }

            connection.disconnect();
        } catch (Exception e) {
            System.err.println("提醒发送失败：" + e.getMessage());
            e.printStackTrace();
        }
    }
}
