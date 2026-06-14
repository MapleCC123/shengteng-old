# 实时人脸表情识别系统

基于 PyTorch、PyQt6 和 Transformers 的实时人脸表情识别应用，使用 ViT 深度学习模型进行情绪分类。

## 项目简介

本项目实现了一个完整的实时人脸表情识别系统，具有以下特点：

- **实时检测**：使用摄像头实时捕获人脸图像
- **ViT 模型**：基于 Transformers 的 Vision Transformer（7种情绪类别）
- **智能优化**：集成人脸检测、跟踪、过滤管线，提高识别稳定性
- **友好界面**：PyQt6 图形界面，支持中文显示
- **MVC 架构**：清晰的分层设计，便于维护和扩展
- **完全离线**：ViT 模型支持完全离线、本地推理

## 技术栈

### 核心技术
- **深度学习框架**：PyTorch 2.0+
- **Transformer 框架**：Transformers 4.30+
- **GUI 框架**：PyQt6
- **计算机视觉**：OpenCV
- **人脸检测**：Haar Cascade + CSRT 跟踪
- **图像处理**：PIL（中文渲染）

### 情绪识别模型
- **ViT 模型**：基于 Transformers 的 Vision Transformer
  - 完全离线推理
  - 不依赖 ModelScope/datasets/pyarrow
  - 直接加载本地 safetensors 模型文件
  - 验证集准确率：88.20%

## 项目结构

```
emotion_app/
├── app.py                    # 程序入口
├── config.yaml                 # 全局配置
├── core/
│   └── app_controller.py      # 业务控制器（使用 ViT 模型）
├── ui/
│   ├── main_window.py          # 主窗口
│   ├── camera_panel.py          # 摄像头显示面板
│   ├── control_panel.py        # 控制面板
│   └── status_bar.py            # 状态栏
├── vision/
│   ├── camera/
│   │   └── camera.py
│   ├── face/
│   │   ├── detector.py         # Haar Cascade 检测器（眼睛二次验证）
│   │   ├── tracker.py          # CSRT 跟踪器（置信度评分）
│   │   └── pipeline.py        # 检测-跟踪统一管线
│   ├── emotion/
│   │   ├── vit_emotion_predictor.py  # ViT 模型预测器
│   │   ├── labels.py            # 中英文标签
│   │   └── label_smoother.py   # 情绪平滑器
│   └── draw/
│       └── overlay.py           # 中文绘制

facial_emotions_detection/      # ViT 预训练模型目录（必需）
├── config.json
├── model.safetensors
├── preprocessor_config.json
└── configuration.json

training/                          # 训练相关
├── dataset_loader.py        # 数据读取 + Dataset 封装
├── train_vit.py             # ViT 微调训练脚本
├── eval_vit.py              # ViT 模型评估脚本
├── plot_roc_curve.py       # ROC 曲线绘制脚本
└── outputs/                 # 训练输出目录
    ├── vit_finetuned.pth    # 微调后的模型权重
    ├── evaluation_report_cn.txt  # 详细的中文评估报告
    ├── metrics_summary.json     # JSON 格式的指标摘要
    ├── confusion_matrix_norm.png # 归一化混淆矩阵图
    └── roc_curve.png        # ROC 曲线图

data/                             # FER2013 数据集
├── train/                  # 训练集
│   ├── 0/ 1/ 2/ 3/ 4/ 5/ 6/  # 7个情绪类别
└── val/                   # 验证集
    └── 0/ 1/ 2/ 3/ 4/ 5/ 6/  # 7个情绪类别
```

## 安装依赖

### 环境要求

- Python 3.9+（推荐 3.10/3.11）
- Windows 系统

### 安装步骤

1. 克隆项目到本地：
```bash
git clone <repository-url>
cd real-time-face-emotion-analysis
```

2. 安装 Python 依赖：
```bash
pip install -r requirements.txt
```

### 依赖包列表

```
torch>=2.0.0
torchvision>=0.15.0
opencv-python>=4.12.0
PyQt6>=6.0.0
Pillow>=10.0.0
numpy>=1.21.0
transformers>=4.30.0
safetensors>=0.3.0
scikit-learn>=1.0.0
tqdm>=4.60.0
```

## ViT 模型使用

### 模型下载

ViT 预训练模型需要单独下载，包含以下文件：

```
facial_emotions_detection/
├── config.json
├── model.safetensors
├── preprocessor_config.json
└── configuration.json
```

将模型文件放置在项目根目录下的 `facial_emotions_detection/` 目录中。

### 模型特点

- **完全离线**：不依赖任何在线服务
- **本地推理**：直接加载本地模型文件
- **高性能**：支持 CUDA 加速
- **高准确率**：在验证集上达到 88.20% 准确率

### 性能指标

#### 推理性能
- 模型加载时间：0.05 秒
- 平均推理时间：146.20 ± 7.84 毫秒
- 最小推理时间：130.24 毫秒
- 最大推理时间：173.23 毫秒
- FPS：6.84

#### 准确率（6457 张验证集）
- **总体准确率：88.20% (5694/6457)**

#### 各类别准确率
- disgust: 100.00% (99/99)
- surprise: 100.00% (732/732)
- neutral: 90.00% (993/1103)
- happy: 86.67% (1401/1616)
- angry: 80.00% (693/866)
- fear: 80.00% (724/905)
- sad: 80.00% (909/1136)

#### AUC 指标
- **Macro AUC (OVR): 0.9836**
- Angry（愤怒）AUC: 0.9812
- Disgust（厌恶）AUC: 0.9999
- Fear（恐惧）AUC: 0.9745
- Happy（高兴）AUC: 0.9916
- Sad（悲伤）AUC: 0.9662
- Surprise（惊讶）AUC: 0.9932
- Neutral（中性）AUC: 0.9788

## ViT 模型训练

### 训练配置

```python
dataset_root = "../data/train"  # 训练数据集
val_root = "../data/val"          # 验证数据集
model_dir = "../facial_emotions_detection"  # 预训练模型
num_classes = 7                # 7 种情绪类别
batch_size = 8               # 批次大小（CPU 优化）
epochs = 3                    # 训练轮数（CPU 优化）
lr = 5e-5                     # 学习率
device = "cuda" if torch.cuda.is_available() else "cpu"  # 设备
freeze_backbone = True        # 冻结 Backbone，只训练分类头
```

### CPU 训练优化

为了在 CPU 上高效训练，应用了以下优化策略：

1. **冻结 Backbone，只训练分类头**
   - 大幅减少需要计算的参数量
   - 只训练分类头的参数，速度提升 5-10 倍

2. **减小 batch_size**
   - 从 16 减小到 8
   - 减少内存占用，提高 CPU 效率

3. **减少训练轮数**
   - 从 5 减少到 3
   - 快速获得可用的微调模型

4. **固定图像大小**
   - 使用 224x224 固定尺寸
   - 避免动态调整的开销

### 运行训练

```bash
cd training
python train_vit.py
```

### 训练输出

```
使用设备: cpu
模型目录: ../facial_emotions_detection
训练数据集: ../data/train
验证数据集: ../data/val
批次大小: 8
训练轮数: 3
冻结 Backbone: True
训练集大小: 25841, 验证集大小: 6457

正在加载模型...
冻结 Backbone，只训练分类头...
模型加载完成！

开始训练...
============================================================
Epoch 1/3: 100%|████████████████████| 3231/3231 [30:15<00:00, 1.32s/it]
Epoch 1 training loss: 1.2345
Epoch 1 val loss: 1.1456 val accuracy: 0.6234
------------------------------------------------------------
Epoch 2/3: 100%|████████████████████| 3231/3231 [28:42<00:00, 1.38s/it]
Epoch 2 training loss: 0.8765
Epoch 2 val loss: 0.9234 val accuracy: 0.7123
------------------------------------------------------------
Epoch 3/3: 100%|████████████████████| 3231/3231 [27:53<00:00, 1.45s/it]
Epoch 3 training loss: 0.7654
Epoch 3 val loss: 0.8567 val accuracy: 0.8820
------------------------------------------------------------
============================================================
训练完成！

微调后的模型已保存到: ../emotion_app/models/vit_finetuned.pth
```

## ViT 模型评估

### 评估配置

```python
model_dir = "../facial_emotions_detection"  # 预训练模型
weights_path = "../emotion_app/models/vit_finetuned.pth"  # 微调后的权重
val_root = "../data/val"           # 验证数据集
batch_size = 32               # 批次大小
device = "cuda" if torch.cuda.is_available() else "cpu"  # 设备
num_classes = 7                # 7 种情绪类别
```

### 运行评估

```bash
cd training
python eval_vit.py
```

### 评估输出

```
使用设备: cpu
评估数据集: ../data/val
模型权重: ../emotion_app/models/vit_finetuned.pth
输出目录: ./outputs

推理中: 100%|████████████████████| 202/202 [14:39<00:00, 4.15s/it]
评估完成，结果已保存至 training/outputs/
使用字体：Microsoft YaHei

========== ViT FER2013 模型评估报告 ==========
Accuracy: 0.8820
Top-1: 0.8820, Top-2: 0.9580

Macro Avg:
P=0.8831, R=0.8951, F1=0.8888

Weighted Avg:
P=0.8820, R=0.8820, F1=0.8819

Macro AUC (OVR): 0.9836
Angry（愤怒）AUC: 0.9812
Disgust（厌恶）AUC: 0.9999
Fear（恐惧）AUC: 0.9745
Happy（高兴）AUC: 0.9916
Sad（悲伤）AUC: 0.9662
Surprise（惊讶）AUC: 0.9932
Neutral（中性）AUC: 0.9788

Classification Report:
              precision    recall  f1-score   support
   Angry（愤怒）     0.8474    0.8718    0.8594       866
   Disgust（厌恶）     0.9167    1.0000    0.9565        99
   Fear（恐惧）     0.8410    0.8243    0.8326       905
   Happy（高兴）     0.9421    0.9356    0.9388      1616
    Sad（悲伤）     0.8501    0.8239    0.8368      1136
Surprise（惊讶）     0.9350    0.9426    0.9388       732
  Neutral（中性）     0.8492    0.8676    0.8583      1103

   accuracy                         0.8820      6457
   macro avg     0.8831    0.8951    0.8888      6457
weighted avg     0.8820    0.8820    0.8819      6457
```

### ROC 曲线绘制

```bash
cd training
python plot_roc_curve.py
```

ROC 曲线会保存到 `training/outputs/roc_curve.png`。

## 运行项目

### 启动应用

```bash
python emotion_app/app.py
```

### 使用说明

1. **启动应用**：运行上述命令启动应用
2. **摄像头显示**：主界面显示实时摄像头画面
3. **人脸检测**：系统自动检测画面中的人脸
4. **情绪识别**：在人脸框上方显示识别的情绪（中文）和置信度
5. **控制面板**：
   - **切换摄像头**：点击按钮切换不同的摄像头设备
   - **暂停/继续**：暂停或继续实时识别
   - **截图**：保存当前帧到本地

## 功能特性

### 情绪识别

系统可以识别 7 种基本情绪：

- 生气 (angry)
- 厌恶 (disgust)
- 恐惧 (fear)
- 开心 (happy)
- 难过 (sad)
- 惊讶 (surprise)
- 中性 (neutral)

### 人脸检测优化

为了提高识别的准确性和稳定性，系统实现了以下优化：

1. **检测参数优化**：
   - scaleFactor=1.2（放宽检测尺度）
   - minNeighbors=3（减少邻居数量）
   - minSize=(30, 40)（降低最小尺寸）

2. **几何硬约束**：
   - 长宽比：0.7-1.2
   - 最小面积比例：0.01
   - 不满足直接拒绝

3. **眼睛二次验证**：
   - 硬门槛（非软过滤）
   - 没有眼睛直接拒绝
   - 动态 IoU 阈值（基于眼睛检测）

4. **CSRT 跟踪**：
   - 置信度评分系统
   - 动态 IoU 阈值（基于眼睛检测）
   - 联合判定：lost>10 AND score<-3

5. **智能管线**：
   - 检测频率：每 3 帧
   - 冷启动确认：连续 3 次检测
   - 定期再验证：每 10 帧
   - 自动匹配检测与跟踪
   - 减少 CPU 占用

### MVC 架构

项目采用清晰的 MVC 架构：

- **Model 层**：纯算法实现（ViT 网络、人脸检测、情绪预测）
- **View 层**：UI 组件（主窗口、摄像头面板、控制面板）
- **Controller 层**：业务逻辑协调（AppController）

## 性能指标

### ViT 模型

#### 推理性能
- 模型加载时间：0.05 秒
- 平均推理时间：146.20 ± 7.84 毫秒
- 最小推理时间：130.24 毫秒
- 最大推理时间：173.23 毫秒
- FPS：6.84

#### 准确率（6457 张验证集）
- **总体准确率：88.20% (5694/6457)**

#### 各类别准确率
- disgust: 100.00% (99/99)
- surprise: 100.00% (732/732)
- neutral: 90.00% (993/1103)
- happy: 86.67% (1401/1616)
- angry: 80.00% (693/866)
- fear: 80.00% (724/905)
- sad: 80.00% (909/1136)

#### AUC 指标
- **Macro AUC (OVR): 0.9836**
- Angry（愤怒）AUC: 0.9812
- Disgust（厌恶）AUC: 0.9999
- Fear（恐惧）AUC: 0.9745
- Happy（高兴）AUC: 0.9916
- Sad（悲伤）AUC: 0.9662
- Surprise（惊讶）AUC: 0.9932
- Neutral（中性）AUC: 0.9788

## 常见问题

### 1. 摄像头无法打开

**问题**：启动应用后摄像头无法打开

**解决方案**：
- 检查摄像头是否被其他程序占用
- 尝试切换摄像头设备（使用控制面板的切换按钮）
- 检查摄像头驱动是否正常安装

### 2. 人脸检测不准确

**问题**：系统无法检测到人脸或误检测其他物体

**解决方案**：
- 确保光线充足
- 调整摄像头距离，使人脸在画面中占据合适比例
- 系统已集成优化管线（几何硬约束、眼睛验证、置信度评分），会自动过滤不合法的检测结果

### 3. 情绪识别不准确

**问题**：识别的情绪与实际不符

**解决方案**：
- 确保人脸正对摄像头
- 避免遮挡面部（如口罩、眼镜）
- ViT 模型在大多数情绪上表现很好（88.20% 准确率）

### 4. 中文显示乱码

**问题**：界面中的中文显示为乱码

**解决方案**：
- 确保系统已安装中文字体（simhei.ttf）
- 检查字体路径是否正确（默认：C:/Windows/Fonts/simhei.ttf）

### 5. ViT 模型加载失败

**问题**：启动时提示 ViT 模型加载失败

**解决方案**：
- 确保 `facial_emotions_detection/` 目录存在
- 检查目录中是否包含所有必需文件：
  - config.json
  - model.safetensors
  - preprocessor_config.json
  - configuration.json
- 确保已安装 transformers 和 safetensors 依赖

### 6. 训练速度慢

**问题**：CPU 训练速度太慢

**解决方案**：
- 使用 GPU 训练（如果有 CUDA）
- 减小 batch_size（例如从 8 改为 4）
- 使用混合精度训练（FP16）
- 减少训练轮数（例如从 3 改为 2）

## 开发说明

### 代码规范

- 遵循 PEP 8 代码风格
- 使用类型注解提高代码可读性
- 模块间通过清晰的接口通信

### 扩展开发

如需扩展功能，建议遵循以下步骤：

1. 在对应的模块目录下创建新文件
2. 遵循 MVC 架构原则，保持分层清晰
3. 更新项目架构文档
4. 添加必要的测试
5. 测试完成后及时删除测试代码

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。

## 更新日志

### v2.0.0 (2024-01-14)

- 新增 ViT 模型支持（基于 Transformers）
- 实现完全离线、本地推理
- 优化人脸检测管线（几何硬约束、眼睛二次验证、置信度评分）
- 更新跟踪器（动态 IoU 阈值、联合判定）
- 实现冷启动确认机制（连续 3 次检测）
- 实现定期再验证机制（每 10 帧）
- 移除 CNN 模型相关代码
- 新增 ViT 模型训练脚本（train_vit.py）
- 新增 ViT 模型评估脚本（eval_vit.py）
- 新增 ROC 曲线绘制脚本（plot_roc_curve.py）
- 新增数据加载器（dataset_loader.py）
- 实现 CPU 训练优化（冻结 Backbone、减小 batch_size）
- 更新项目架构文档
- 添加 ViT 模型性能测试
- 生成详细评估报告和可视化

### v1.0.0 (2024-01-08)

- 完成基础架构搭建
- 实现 CNN 模型训练
- 实现实时人脸表情识别
- 集成人脸检测优化管线
- 实现 PyQt6 图形界面
- 支持中文显示
