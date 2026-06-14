package com.group8.elderlycompanions.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;

@RestController
public class CameraController {

    @Value("${camera.stream.url}")
    private String cameraStreamUrl;
    private final RestTemplate restTemplate = new RestTemplate();

    @GetMapping("/live-stream")
    public void getLiveStream(HttpServletResponse response) {
        // 设置响应头
        response.setContentType("multipart/x-mixed-replace; boundary=frame");
        response.setStatus(HttpStatus.OK.value());
        
        try {
            // 从Python客户端获取视频流
            restTemplate.execute(
                cameraStreamUrl,
                HttpMethod.GET,
                requestCallback -> {
                    // 设置请求头
                    requestCallback.getHeaders().setAccept(List.of(MediaType.ALL));
                },
                clientResponse -> handleClientResponse(clientResponse, response)
            );
        } catch (Exception e) {
            handleStreamError(response, e);
        }
    }

    private Object handleClientResponse(ClientHttpResponse clientResponse, HttpServletResponse response) throws IOException {
        // 检查响应状态
        if (!clientResponse.getStatusCode().is2xxSuccessful()) {
            throw new RuntimeException("摄像头服务不可用: " + clientResponse.getStatusText());
        }
        
        // 获取响应体输入流
        try (InputStream inputStream = clientResponse.getBody();
             OutputStream outputStream = response.getOutputStream()) {
            // 创建字节缓冲区
            byte[] buffer = new byte[8192]; // 增大缓冲区提高性能
            int bytesRead;
            
            // 持续读取并写入响应流
            while ((bytesRead = inputStream.read(buffer)) != -1) {
                outputStream.write(buffer, 0, bytesRead);
                outputStream.flush();
            }
        }
        return null;
    }

    // 实际生产环境中应这样实现
    @GetMapping("/live-stream-prod")
    public void getLiveStreamProduction(HttpServletResponse response) {
        response.setContentType("multipart/x-mixed-replace; boundary=frame");
        
        new Thread(() -> {
            try {
                restTemplate.execute(cameraStreamUrl, HttpMethod.GET, null, clientResponse -> {
                    try (InputStream is = clientResponse.getBody();
                         OutputStream os = response.getOutputStream()) {
                        
                        byte[] buffer = new byte[8192];
                        int bytesRead;
                        while ((bytesRead = is.read(buffer)) != -1) {
                            os.write(buffer, 0, bytesRead);
                            os.flush();
                        }
                    }
                    return null;
                });
            } catch (Exception e) {
                handleStreamError(response, e);
            }
        }).start();
    }

    private void handleStreamError(HttpServletResponse response, Exception e) {
        try {
            response.resetBuffer();
            response.setContentType("text/plain");
            response.setCharacterEncoding(StandardCharsets.UTF_8.name());
            response.getWriter().println("视频流错误: " + e.getMessage());
            response.flushBuffer();
        } catch (IOException ex) {
            ex.printStackTrace();
        }
    }

    @GetMapping("/")
    public String index() {
        return """
            <!DOCTYPE html>
            <html lang="zh-CN">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>本机摄像头实时监控</title>
                <style>
                    :root {
                        --primary: #3498db;
                        --success: #2ecc71;
                        --danger: #e74c3c;
                        --dark: #2c3e50;
                        --light: #ecf0f1;
                    }
                    
                    * {
                        box-sizing: border-box;
                        margin: 0;
                        padding: 0;
                    }
                    
                    body {
                        font-family: 'Segoe UI', system-ui, sans-serif;
                        background: linear-gradient(135deg, #1a2a6c, #b21f1f, #1a2a6c);
                        color: var(--light);
                        line-height: 1.6;
                        min-height: 100vh;
                        padding: 20px;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                    }
                    
                    .container {
                        background: rgba(44, 62, 80, 0.92);
                        backdrop-filter: blur(10px);
                        border-radius: 16px;
                        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
                        padding: 30px;
                        max-width: 900px;
                        width: 100%;
                        text-align: center;
                        overflow: hidden;
                        position: relative;
                    }
                    
                    .container::before {
                        content: "";
                        position: absolute;
                        top: -50%;
                        left: -50%;
                        width: 200%;
                        height: 200%;
                        background: radial-gradient(circle, rgba(52, 152, 219, 0.1) 0%, transparent 70%);
                        z-index: -1;
                    }
                    
                    h1 {
                        color: white;
                        margin-bottom: 10px;
                        font-size: 2.5rem;
                        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
                    }
                    
                    .subtitle {
                        color: #bdc3c7;
                        margin-bottom: 30px;
                        font-size: 1.1rem;
                    }
                    
                    .video-wrapper {
                        position: relative;
                        margin: 25px auto;
                        width: 100%;
                        max-width: 720px;
                        border-radius: 12px;
                        overflow: hidden;
                        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4);
                        aspect-ratio: 16/9;
                        background: #000;
                        border: 2px solid rgba(255, 255, 255, 0.1);
                    }
                    
                    .video-feed {
                        width: 100%;
                        height: 100%;
                        object-fit: cover;
                        display: block;
                        transition: opacity 0.3s;
                    }
                    
                    .status-card {
                        background: rgba(0, 0, 0, 0.3);
                        border-radius: 12px;
                        padding: 20px;
                        margin: 25px 0;
                        text-align: left;
                        border-left: 4px solid var(--primary);
                    }
                    
                    .status-header {
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        margin-bottom: 15px;
                    }
                    
                    .status-title {
                        font-size: 1.2rem;
                        font-weight: 600;
                        color: var(--primary);
                    }
                    
                    .status-indicator {
                        display: inline-block;
                        width: 12px;
                        height: 12px;
                        border-radius: 50%;
                        margin-right: 8px;
                    }
                    
                    .status-connected { background: var(--success); }
                    .status-disconnected { background: var(--danger); }
                    .status-connecting { background: #f39c12; }
                    
                    .status-text {
                        font-weight: 500;
                        display: flex;
                        align-items: center;
                    }
                    
                    .instructions {
                        background: rgba(41, 128, 185, 0.15);
                        border-radius: 12px;
                        padding: 20px;
                        margin: 25px 0;
                        text-align: left;
                        border: 1px solid rgba(52, 152, 219, 0.3);
                    }
                    
                    .instructions h3 {
                        color: var(--primary);
                        margin-bottom: 15px;
                        display: flex;
                        align-items: center;
                        gap: 10px;
                    }
                    
                    .steps {
                        list-style-type: none;
                        counter-reset: step-counter;
                    }
                    
                    .step {
                        counter-increment: step-counter;
                        padding: 12px 15px 12px 45px;
                        margin-bottom: 12px;
                        background: rgba(0, 0, 0, 0.2);
                        border-radius: 8px;
                        position: relative;
                        transition: transform 0.2s;
                    }
                    
                    .step:hover {
                        transform: translateX(5px);
                        background: rgba(0, 0, 0, 0.3);
                    }
                    
                    .step::before {
                        content: counter(step-counter);
                        position: absolute;
                        left: 15px;
                        top: 50%;
                        transform: translateY(-50%);
                        width: 26px;
                        height: 26px;
                        background: var(--primary);
                        color: white;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-weight: bold;
                        font-size: 0.9rem;
                    }
                    
                    .controls {
                        display: flex;
                        gap: 15px;
                        justify-content: center;
                        margin-top: 20px;
                    }
                    
                    button {
                        background: var(--primary);
                        color: white;
                        border: none;
                        padding: 12px 25px;
                        border-radius: 50px;
                        cursor: pointer;
                        font-weight: 600;
                        transition: all 0.3s;
                        display: inline-flex;
                        align-items: center;
                        gap: 8px;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    }
                    
                    button:hover {
                        background: #2980b9;
                        transform: translateY(-2px);
                        box-shadow: 0 6px 8px rgba(0, 0, 0, 0.15);
                    }
                    
                    button:active {
                        transform: translateY(0);
                    }
                    
                    footer {
                        margin-top: 30px;
                        color: #95a5a6;
                        font-size: 0.9rem;
                    }
                    
                    @media (max-width: 768px) {
                        .container {
                            padding: 20px;
                        }
                        
                        h1 {
                            font-size: 2rem;
                        }
                        
                        .video-wrapper {
                            margin: 15px auto;
                        }
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🔍 本机摄像头实时监控</h1>
                    <p class="subtitle">基于Spring Boot与Python的实时监控系统</p>
                    
                    <div class="video-wrapper">
                        <img id="videoFeed" class="video-feed" src="/live-stream-prod" alt="实时监控画面">
                    </div>
                    
                    <div class="status-card">
                        <div class="status-header">
                            <div class="status-title">连接状态</div>
                            <div id="connectionStatus" class="status-text">
                                <span class="status-indicator status-connecting"></span>
                                正在连接摄像头...
                            </div>
                        </div>
                        <div id="lastUpdated">最后更新: --:--:--</div>
                    </div>
                    
                    <div class="instructions">
                        <h3>📝 使用说明</h3>
                        <ul class="steps">
                            <li class="step">运行Python客户端程序：<code>python camera_client.py</code></li>
                            <li class="step">启动Spring Boot应用程序</li>
                            <li class="step">访问此页面查看实时视频监控画面</li>
                            <li class="step">如需结束监控，请关闭Python客户端程序</li>
                        </ul>
                    </div>
                    
                    <div class="controls">
                        <button onclick="refreshPage()">
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
                                <path d="M8 3a5 5 0 1 0 4.546 2.914.5.5 0 0 1 .908-.417A6 6 0 1 1 8 2v1z"/>
                                <path d="M8 4.466V.534a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384L8.41 4.658A.25.25 0 0 1 8 4.466z"/>
                            </svg>
                            刷新连接
                        </button>
                        <button onclick="toggleFullscreen()">
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
                                <path d="M1.5 1a.5.5 0 0 0-.5.5v4a.5.5 0 0 1-1 0v-4A1.5 1.5 0 0 1 1.5 0h4a.5.5 0 0 1 0 1h-4zM10 .5a.5.5 0 0 1 .5-.5h4A1.5 1.5 0 0 1 16 1.5v4a.5.5 0 0 1-1 0v-4a.5.5 0 0 0-.5-.5h-4a.5.5 0 0 1-.5-.5zM.5 10a.5.5 0 0 1 .5.5v4a.5.5 0 0 0 .5.5h4a.5.5 0 0 1 0 1h-4A1.5 1.5 0 0 1 0 14.5v-4a.5.5 0 0 1 .5-.5zm15 0a.5.5 0 0 1 .5.5v4a1.5 1.5 0 0 1-1.5 1.5h-4a.5.5 0 0 1 0-1h4a.5.5 0 0 0 .5-.5v-4a.5.5 0 0 1 .5-.5z"/>
                            </svg>
                            全屏查看
                        </button>
                    </div>
                    
                    <footer>
                        Spring Boot 监控系统 &copy; 2023 | 实时视频流传输
                    </footer>
                </div>
                
                <script>
                    const videoFeed = document.getElementById('videoFeed');
                    const statusElement = document.getElementById('connectionStatus');
                    const lastUpdatedElement = document.getElementById('lastUpdated');
                    
                    // 更新连接状态
                    function updateStatus(isConnected) {
                        const indicator = statusElement.querySelector('.status-indicator');
                        indicator.className = 'status-indicator ' + 
                            (isConnected ? 'status-connected' : 'status-disconnected');
                        
                        statusElement.innerHTML = isConnected ? 
                            '<span class="status-indicator status-connected"></span> 摄像头已连接' : 
                            '<span class="status-indicator status-disconnected"></span> 摄像头连接断开';
                    }
                    
                    // 更新最后活动时间
                    function updateLastActive() {
                        const now = new Date();
                        lastUpdatedElement.textContent = `最后更新: ${now.toLocaleTimeString()}`;
                    }
                    
                    // 检查视频流状态
                    function checkVideoStatus() {
                        if (videoFeed.naturalWidth > 0) {
                            updateStatus(true);
                        } else {
                            updateStatus(false);
                        }
                        updateLastActive();
                    }
                    
                    // 刷新页面
                    function refreshPage() {
                        location.reload();
                    }
                    
                    // 切换全屏
                    function toggleFullscreen() {
                        const container = document.querySelector('.container');
                        if (container.requestFullscreen) {
                            container.requestFullscreen();
                        } else if (container.mozRequestFullScreen) {
                            container.mozRequestFullScreen();
                        } else if (container.webkitRequestFullscreen) {
                            container.webkitRequestFullscreen();
                        } else if (container.msRequestFullscreen) {
                            container.msRequestFullscreen();
                        }
                    }
                    
                    // 定期检查视频流状态
                    setInterval(checkVideoStatus, 2000);
                    
                    // 初始检查
                    setTimeout(checkVideoStatus, 1000);
                </script>
            </body>
            </html>
        """;
    }
}