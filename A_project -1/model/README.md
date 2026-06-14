# 云端-本地表情识别系统

## 项目介绍

本项目实现了一个云端-本地架构的表情识别系统，使用基于 Vision Transformer (ViT) 的预训练模型，实现实时面部表情检测功能。模型可以识别 7 种基本表情：悲伤、厌恶、愤怒、中性、恐惧、惊讶和快乐。

## 系统架构

- **云端服务**：运行在 IP 为 10.62.100.31 的服务器上，加载表情识别模型并提供 API 接口
- **本地客户端**：在本地运行，捕获摄像头画面并发送到云端服务进行表情检测，然后显示结果

## 依赖项

### 云端服务依赖
- Python 3.7+
- PyTorch
- transformers
- Flask
- Pillow

### 本地客户端依赖
- Python 3.7+
- OpenCV
- requests

## 安装依赖

### 云端服务
```bash
pip install torch transformers flask Pillow
```

### 本地客户端
```bash
pip install opencv-python requests
```

## 使用方法

### 1. 启动云端服务
在 IP 为 10.62.100.31 的服务器上运行：

```bash
python cloud_server.py
```

### 2. 运行本地客户端
在本地机器上运行：

```bash
python local_client.py
```

程序会自动打开摄像头，实时捕获画面并发送到云端服务进行表情检测，然后在本地显示结果。按 ESC 键退出。

## 模型信息

- 模型类型：Vision Transformer (ViT) 用于图像分类
- 输入尺寸：224x224 像素 RGB 图像
- 输出类别：7 种表情
- 模型来源：dima806/facial_emotions_image_detection

## 表情类别

模型可以识别以下 7 种表情：

1. sad (悲伤)
2. disgust (厌恶)
3. angry (愤怒)
4. neutral (中性)
5. fear (恐惧)
6. surprise (惊讶)
7. happy (快乐)
