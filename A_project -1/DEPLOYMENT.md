# 老年陪伴系统部署文档

## 1. 文档目的

本文档基于当前代码仓库实际内容整理，目标是提供一份可执行的部署说明，覆盖以下模块：

- `ElderlyCompanions`：Spring Boot 后端
- `vue-admin`：Vue 3 管理后台
- `vue-app`：uni-app 用户端
- `model`：表情识别模型服务
- `chat`：语音陪伴与用药提醒服务

如果你只需要最小可运行版本，至少部署以下 4 个部分：

1. MySQL
2. Redis
3. Spring Boot 后端
4. `vue-admin` 管理后台

如果你还需要实时视频、情绪识别、语音提醒/陪伴，再额外部署：

5. `vue-app/flask_server.py` 摄像头视频流服务
6. `model/cloud/cloud_server.py` 表情识别服务
7. `chat/chat_with_deepseek.py` 语音陪伴与提醒服务

## 2. 系统架构

当前系统是一个多模块组合项目，模块依赖关系如下：

- 管理后台 `vue-admin`
  - 通过 Vite 代理访问 Spring Boot 后端
  - 开发代理目标当前写死为 `http://47.109.154.85:8080`
- 用户端 `vue-app`
  - 为 uni-app 项目，可编译为微信小程序或 APP
  - 接口地址当前写死为 `http://47.109.154.85:8080`
- 后端 `ElderlyCompanions`
  - 默认端口 `8080`
  - 依赖 MySQL
  - 依赖 Redis
  - 通过 `camera.stream.url` 读取视频流，默认是 `http://localhost:5000/video_feed`
  - 定时任务每分钟调用本机 `5002` 端口发送用药提醒
- 视频流服务 `vue-app/flask_server.py`
  - 默认端口 `5000`
  - 从本机摄像头采集画面并输出 `/video_feed`
- 情绪识别服务 `model/cloud/cloud_server.py`
  - 默认端口 `5000`
  - 对外提供 `/predict`
- 语音陪伴服务 `chat/chat_with_deepseek.py`
  - 默认端口 `5002`
  - 对外提供 `/reminder`
  - 同时依赖 DeepSeek API、Vosk、本地音频设备和表情识别接口

## 3. 部署方式建议

### 3.1 推荐方式

建议按下面两种模式选一种：

- 模式 A：只部署“后台管理 + 后端 + 数据库”
  - 适合先完成演示、答辩、后台管理
  - 难度最低
- 模式 B：完整部署
  - 包含视频流、情绪识别、语音提醒、移动端
  - 适合完整业务演示

### 3.2 机器规划建议

为了避免端口冲突，建议按下面方式部署：

- 服务器 A
  - MySQL
  - Redis
  - Spring Boot 后端
  - Nginx
  - `vue-admin` 打包产物
- 设备 B（带摄像头、麦克风、音箱）
  - `vue-app/flask_server.py`
  - `model/cloud/cloud_server.py`
  - `chat/chat_with_deepseek.py`

原因：

- `vue-app/flask_server.py` 和 `model/cloud/cloud_server.py` 都默认占用 `5000`，不能直接同时运行在同一台机器同一端口。
- `chat/chat_with_deepseek.py` 依赖本地摄像头、麦克风和音频输出，更适合部署在终端设备而不是纯云服务器。

## 4. 环境要求

### 4.1 基础软件版本

- JDK 17
- Maven 3.9+
- Node.js 20.19+ 或 22.12+
- npm 10+
- MySQL 8.0+
- Redis 6.x 或 7.x
- Python 3.10 或 3.11
- Windows 10/11 或 Linux

### 4.2 代码中已确认的关键依赖

后端 `ElderlyCompanions/pom.xml` 包含：

- Spring Boot 3.5.9
- MyBatis
- MySQL 驱动 8.0.33
- Redis
- JWT
- 阿里云 OSS SDK

管理后台 `vue-admin/package.json` 包含：

- Vue 3
- Vue Router 4
- Vite 7

表情识别 `model/cloud/real-time-face-emotion-analysis/requirements.txt` 包含：

- torch
- torchvision
- opencv-python
- opencv-contrib-python
- PyQt6
- Pillow
- transformers
- scikit-learn

语音陪伴 `chat/chat_with_deepseek.py` 实际使用到：

- openai
- pyaudio
- vosk
- flask
- opencv-python
- requests
- pillow
- edge-tts 或 pyttsx3
- playsound3 或 winsound
- pygame（可选）

## 5. 目录说明

```text
A_project -1/
├─ ElderlyCompanions/                # Java 后端
├─ vue-admin/                        # 管理后台
├─ vue-app/                          # uni-app 用户端
├─ model/                            # 表情识别模型服务
├─ chat/                             # 语音陪伴与提醒服务
├─ video/                            # 其他视频相关目录
└─ DEPLOYMENT.md                     # 当前部署文档
```

## 6. 数据库部署

### 6.1 创建数据库

后端默认连接的数据库名为：

- `elderly_companions`

创建命令：

```sql
CREATE DATABASE elderly_companions
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_general_ci;
```

### 6.2 导入初始化脚本

仓库中已找到两个 SQL 文件：

- `vue-admin/elderly_companions.sql`
- `vue-admin/new.sql`

建议导入顺序：

1. `elderly_companions.sql`
2. `new.sql`

说明：

- `elderly_companions.sql` 包含大部分业务表及部分初始化数据
- `new.sql` 新增 `tb_health_dashboard` 健康看板表及示例数据

导入示例：

```bash
mysql -uroot -p elderly_companions < vue-admin/elderly_companions.sql
mysql -uroot -p elderly_companions < vue-admin/new.sql
```

### 6.3 当前数据库连接配置

后端配置文件：`ElderlyCompanions/src/main/resources/application.properties`

当前默认值：

```properties
spring.datasource.url=jdbc:mysql://localhost:3306/elderly_companions?useUnicode=true&characterEncoding=UTF-8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true&useSSL=false
spring.datasource.username=root
spring.datasource.password=1
```

生产环境务必改成真实数据库地址和强密码。

## 7. Redis 部署

### 7.1 当前 Redis 配置

后端当前配置：

```properties
spring.data.redis.host=192.168.200.131
spring.data.redis.port=6379
spring.data.redis.database=0
spring.data.redis.password=
```

### 7.2 作用

后端多个 Service 已使用 Redis 做缓存，包括但不限于：

- 用户列表
- 设备列表
- 联系人列表
- 健康看板
- 用药记录
- 告警记录

如果 Redis 未启动，后端相关接口大概率会报错，因此 Redis 不是可选项。

### 7.3 建议配置

如果 Redis 与后端部署在同一台服务器，建议改为：

```properties
spring.data.redis.host=127.0.0.1
spring.data.redis.port=6379
spring.data.redis.database=0
spring.data.redis.password=你的Redis密码
```

## 8. Spring Boot 后端部署

### 8.1 修改配置

编辑文件：

- `ElderlyCompanions/src/main/resources/application.properties`

建议至少修改以下内容：

```properties
spring.datasource.url=jdbc:mysql://127.0.0.1:3306/elderly_companions?useUnicode=true&characterEncoding=UTF-8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
spring.datasource.username=root
spring.datasource.password=你的数据库密码

spring.data.redis.host=127.0.0.1
spring.data.redis.port=6379
spring.data.redis.database=0
spring.data.redis.password=你的Redis密码

camera.stream.url=http://设备B的IP:5000/video_feed
```

说明：

- 如果视频流服务和后端不在同一台机器，`camera.stream.url` 必须改成实际设备 IP。
- 后端默认端口是 `8080`，当前没有显式修改 `server.port`，所以沿用 Spring Boot 默认值。

### 8.2 OSS 环境变量

项目 README 中提到需要配置阿里云 OSS 环境变量：

- `OSS_ACCESS_KEY_ID`
- `OSS_ACCESS_KEY_SECRET`

Windows 设置示例：

```powershell
$env:OSS_ACCESS_KEY_ID="你的KeyId"
$env:OSS_ACCESS_KEY_SECRET="你的KeySecret"
```

持久化设置示例：

```powershell
setx OSS_ACCESS_KEY_ID "你的KeyId"
setx OSS_ACCESS_KEY_SECRET "你的KeySecret"
```

注意：

- 仓库中已有历史密钥痕迹，不建议继续使用。
- 请在云平台控制台重新生成并替换为你自己的密钥。

### 8.3 本地运行

进入后端目录：

```bash
cd ElderlyCompanions
```

启动：

```bash
mvn clean package -DskipTests
java -jar target/ElderlyCompanions-0.0.1-SNAPSHOT.jar
```

### 8.4 Docker 运行

项目已自带 Dockerfile：`ElderlyCompanions/Dockerfile`

构建镜像：

```bash
cd ElderlyCompanions
mvn clean package -DskipTests
docker build -t elderly-companions-backend .
```

启动容器：

```bash
docker run -d \
  --name elderly-companions-backend \
  -p 8080:8080 \
  -e OSS_ACCESS_KEY_ID=你的KeyId \
  -e OSS_ACCESS_KEY_SECRET=你的KeySecret \
  elderly-companions-backend
```

如果数据库、Redis、视频流服务不在容器内，请确保容器可以访问到这些外部地址。

## 9. 管理后台 `vue-admin` 部署

### 9.1 当前前端代理配置

文件：`vue-admin/vite.config.js`

当前开发配置：

- 本地端口：`5175`
- 代理前缀：`/api`
- 代理目标：`http://47.109.154.85:8080`

### 9.2 修改开发环境代理

把 `target` 改成你的后端地址，例如：

```js
target: 'http://127.0.0.1:8080'
```

如果前后端不在一台机器，可改为：

```js
target: 'http://你的后端服务器IP:8080'
```

### 9.3 安装与启动

```bash
cd vue-admin
npm install
npm run dev
```

启动后访问：

- `http://localhost:5175`

### 9.4 生产打包

```bash
cd vue-admin
npm install
npm run build
```

打包产物默认在：

- `vue-admin/dist`

### 9.5 Nginx 部署示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /data/www/vue-admin/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

说明：

- 前端代码通过 `/api/admin/*` 访问后端。
- Nginx 反代时要把 `/api/` 转发到后端根路径。

## 10. 用户端 `vue-app` 部署

### 10.1 项目性质

`vue-app` 不是普通 Vue Web 项目，而是 `uni-app` 项目，当前已存在：

- `manifest.json`
- `pages.json`
- `unpackage/dist/dev/mp-weixin`
- `unpackage/dist/dev/app-plus`

因此它更适合：

- 微信小程序发布
- Android App 打包

### 10.2 当前接口地址

文件：`vue-app/api/request.js`

当前写死：

```js
const BASE_URL = 'http://47.109.154.85:8080'
```

部署前必须改成你的后端地址。

例如：

```js
const BASE_URL = 'http://你的服务器IP:8080'
```

如果是微信小程序，建议使用 HTTPS 域名，并确保已在微信公众平台配置合法域名。

### 10.3 运行方式

该项目更像 HBuilderX 工程，推荐使用 HBuilderX 打开 `vue-app` 目录，然后：

1. 运行到浏览器进行调试
2. 运行到微信开发者工具
3. 打包 Android App

### 10.4 相关权限

`manifest.json` 中已声明 Android 权限，包括：

- 网络访问
- 摄像头
- WiFi 状态
- 唤醒锁

如果发布为 APP，需在打包后实机验证摄像头和网络权限是否正常。

## 11. 视频流服务部署

### 11.1 服务位置

文件：

- `vue-app/flask_server.py`

### 11.2 服务作用

该服务会：

- 打开本机摄像头
- 将画面压缩为 MJPEG 流
- 通过 `/video_feed` 输出

后端通过：

- `/live-stream`
- `/live-stream-prod`

间接代理这个视频流。

### 11.3 启动方式

安装依赖：

```bash
pip install flask opencv-python
```

启动：

```bash
cd vue-app
python flask_server.py
```

默认监听：

- `0.0.0.0:5000`

访问测试：

- `http://localhost:5000/video_feed`

### 11.4 注意事项

- 该服务与模型服务 `model/cloud/cloud_server.py` 默认都占用 `5000` 端口。
- 两者不能直接在同机同端口同时启动。
- 完整部署时，建议：
  - 视频流服务保留 `5000`
  - 模型服务改成其他端口，例如 `5001`
  - 然后同步修改 `chat/chat_with_deepseek.py` 中的 `EMOTION_API_URL`

## 12. 表情识别模型服务部署

### 12.1 服务位置

文件：

- `model/cloud/cloud_server.py`

### 12.2 功能

该服务使用 Hugging Face ViT 模型识别人脸情绪，对外接口：

- `POST /predict`

请求体格式：

```json
{
  "image": "base64编码后的图片"
}
```

返回示例：

```json
{
  "emotion": "sad",
  "confidence": 0.91
}
```

### 12.3 模型目录要求

代码中模型目录写死为：

```python
model_path = "real-time-face-emotion-analysis/facial_emotions_detection"
```

因此需要确保以下目录存在：

- `model/cloud/real-time-face-emotion-analysis/facial_emotions_detection`

其中至少包含：

- `config.json`
- `model.safetensors`
- `preprocessor_config.json`
- `configuration.json`

### 12.4 安装依赖

```bash
cd model/cloud/real-time-face-emotion-analysis
pip install -r requirements.txt
```

如果只跑推理服务，至少需要：

```bash
pip install flask torch torchvision transformers pillow safetensors
```

### 12.5 启动方式

```bash
cd model
python cloud/cloud_server.py
```

当前默认监听：

- `localhost:5000`

### 12.6 推荐调整

由于 `5000` 与视频流服务冲突，建议改成：

```python
app.run(host='0.0.0.0', port=5001)
```

同时把 `chat/chat_with_deepseek.py` 中：

```python
EMOTION_API_URL = "http://localhost:5000/predict"
```

改成：

```python
EMOTION_API_URL = "http://127.0.0.1:5001/predict"
```

## 13. 语音陪伴与用药提醒服务部署

### 13.1 服务位置

文件：

- `chat/chat_with_deepseek.py`

### 13.2 服务作用

该程序包含两个角色：

- 常驻 Flask 服务，监听 `5002`，接收后端用药提醒
- 本地语音陪伴程序，支持：
  - 麦克风收音
  - Vosk 语音识别
  - DeepSeek 对话
  - 语音播报
  - 周期性情绪检测

### 13.3 与后端的关系

后端定时任务 `MedicineReminderTask` 每分钟检查一次用药提醒，并向以下地址发起 POST：

- `http://localhost:5002/reminder`

这意味着：

- `chat_with_deepseek.py` 必须和后端部署在同一台机器，或者
- 你需要修改后端代码中的 `localhost:5002` 为实际服务地址后重新打包

### 13.4 Python 依赖

建议新建虚拟环境并安装：

```bash
pip install openai flask pyaudio vosk requests pillow opencv-python edge-tts pyttsx3 playsound3 pygame
```

### 13.5 其他资源要求

程序中还要求以下资源存在：

- `chat/vosk-model-small-cn-0.22`
- `chat/music/` 目录中的 mp3 文件

### 13.6 DeepSeek 配置

当前代码内写有固定 API Key 和：

- `base_url="https://api.deepseek.com"`

生产环境不要继续使用仓库中的写法，建议改成环境变量方式，例如：

```powershell
$env:DEEPSEEK_API_KEY="你的DeepSeekKey"
```

然后在代码中读取：

```python
api_key=os.getenv("DEEPSEEK_API_KEY")
```

### 13.7 启动方式

```bash
cd chat
python chat_with_deepseek.py
```

启动后会：

- 监听 `5002`
- 尝试连接情绪识别服务
- 进入语音对话循环

## 14. 推荐启动顺序

### 14.1 最小部署

1. 启动 MySQL
2. 导入 SQL
3. 启动 Redis
4. 启动 Spring Boot 后端
5. 启动 `vue-admin`

### 14.2 完整部署

1. 启动 MySQL
2. 导入 SQL
3. 启动 Redis
4. 启动视频流服务 `vue-app/flask_server.py`
5. 启动情绪识别服务 `model/cloud/cloud_server.py`
6. 启动语音陪伴服务 `chat/chat_with_deepseek.py`
7. 启动 Spring Boot 后端
8. 启动 `vue-admin`
9. 编译并发布 `vue-app`

## 15. 部署后验证

### 15.1 后端验证

访问：

- `http://服务器IP:8080/`

代码中根路径会返回一个实时监控页面。

### 15.2 管理后台验证

访问：

- `http://服务器IP`
- 或 `http://localhost:5175`

验证项：

- 管理员登录能否成功
- 用户管理列表能否打开
- 设备管理、健康看板能否加载

### 15.3 视频流验证

访问：

- `http://设备IP:5000/video_feed`
- `http://后端IP:8080/live-stream-prod`

### 15.4 语音提醒验证

向提醒服务发送测试请求：

```bash
curl -X POST http://127.0.0.1:5002/reminder \
  -H "Content-Type: application/json" \
  -d "{\"userId\":\"1\",\"message\":\"阿司匹林 1片\"}"
```

如果成功，应能听到语音播报。

### 15.5 情绪识别验证

向 `POST /predict` 提交一张 base64 图片，确认返回 `emotion` 和 `confidence`。

## 16. 常见问题

### 16.1 后端启动报数据库连接失败

排查：

- MySQL 是否启动
- 数据库名是否为 `elderly_companions`
- 用户名密码是否正确
- `3306` 端口是否开放

### 16.2 后端启动报 Redis 连接失败

排查：

- Redis 是否启动
- `application.properties` 中的 Redis 地址是否正确
- 是否设置了密码却未填写

### 16.3 管理后台打开后接口 404 或跨域失败

排查：

- `vue-admin/vite.config.js` 中代理地址是否已改对
- 后端是否正常运行在 `8080`
- Nginx 是否正确转发 `/api/`

### 16.4 用户端无法请求接口

排查：

- `vue-app/api/request.js` 中 `BASE_URL` 是否已改成你的服务器地址
- 微信小程序是否合法域名是否已配置
- 是否使用了 HTTPS

### 16.5 视频流无法显示

排查：

- `vue-app/flask_server.py` 是否启动
- 摄像头是否被其他程序占用
- `camera.stream.url` 是否配置成正确地址

### 16.6 完整功能启动时报端口冲突

当前已确认的端口冲突点：

- 视频流服务默认 `5000`
- 情绪识别服务默认 `5000`

解决方案：

- 保留一个服务继续使用 `5000`
- 另一个服务改为 `5001` 或其他端口
- 同步修改调用方配置

### 16.7 用药提醒不生效

排查：

- `chat_with_deepseek.py` 是否在运行
- 是否正常监听 `5002`
- 后端与提醒服务是否在同一台机器
- 数据库 `tb_use_medicine` 是否存在有效提醒数据

## 17. 安全与上线建议

当前仓库里存在一些不适合直接上线的配置，部署前建议统一整改：

1. 替换所有硬编码地址
   - `vue-admin/vite.config.js`
   - `vue-app/api/request.js`
   - `application.properties`
   - `chat/chat_with_deepseek.py`

2. 替换所有明文密钥
   - OSS Key
   - DeepSeek API Key

3. 使用环境变量或 `.env` 文件管理密钥

4. 前端和接口尽量走 HTTPS

5. MySQL、Redis 不要暴露到公网

6. 为后端增加生产环境日志、监控和进程守护
   - Linux 可用 `systemd`
   - Docker 可用 `restart=always`

7. 给 Python 常驻程序增加守护方式
   - `supervisor`
   - `systemd`
   - Docker

## 18. 建议的最终上线方案

如果你要做一个稳定、便于展示的版本，建议采用下面方案：

- 云服务器
  - MySQL
  - Redis
  - Spring Boot 后端
  - Nginx
  - `vue-admin/dist`
- 本地设备或树莓派
  - 摄像头视频流服务 `5000`
  - 情绪识别服务 `5001`
  - 语音陪伴服务 `5002`

并做以下配置：

- 后端 `camera.stream.url` 指向本地设备 `5000`
- `chat_with_deepseek.py` 的 `EMOTION_API_URL` 指向本地设备 `5001`
- 如后端不在本地设备上，修改 `MedicineReminderTask` 中的提醒目标地址，避免固定写死 `localhost:5002`

## 19. 本次整理的关键结论

基于当前代码，部署时最容易踩坑的点有 4 个：

1. 后端强依赖 Redis，不是可有可无。
2. `vue-app` 和 `vue-admin` 都写了固定后端地址，上线前必须改。
3. 视频流服务和模型服务默认都占用 `5000`，需要手动错开端口。
4. 用药提醒服务默认写死 `localhost:5002`，如果后端和语音服务不在同机，需要改代码。

---

如果你接下来需要，我可以继续帮你做两件事中的任意一件：

- 直接把这套系统再整理成一份“服务器正式部署版文档”
- 或者继续帮你把代码里的硬编码地址、端口和密钥改成可配置版本
