# 系统架构文档

## 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                         用户交互层                            │
│                    (语音输入/语音输出)                        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      感知层 (Perception)                      │
│  - 唤醒词检测 (谐音匹配、模糊匹配)                            │
│  - 语音识别 (Whisper)                                        │
│  - 事件分类 (摔倒/情绪/对话)                                  │
│  - 音乐控制命令快速检测                                       │
│  - 告别意图检测                                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      编排层 (Orchestrator)                    │
│  - 工具调用协调                                              │
│  - ACTION 解析                                               │
│  - 回退机制                                                  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      对话层 (Dialogue)                        │
│  - LLM 交互 (Qwen3-8B)                                       │
│  - 对话历史管理                                              │
│  - 回复生成                                                  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      任务层 (Task)                            │
│  - 工具注册                                                  │
│  - 工具执行                                                  │
│  - 参数解析                                                  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      工具层 (Tools)                           │
│  音乐 | 新闻 | 天气 | 菜谱 | 时间 | 摔倒检测 | 情绪检测      │
└─────────────────────────────────────────────────────────────┘
```

## 数据流

### 1. 用户输入流程

```
用户说话
  ↓
录音器 (Recorder)
  ↓ [音频数据]
语音识别 (ASR/Whisper)
  ↓ [文本]
感知层 (PerceptionAgent)
  ↓ [分类/检测]
编排层 (OrchestratorAgent)
  ↓ [工具调用]
对话层 (DialogueAgent)
  ↓ [LLM 响应]
任务层 (TaskAgent)
  ↓ [工具执行]
工具层 (Tools)
  ↓ [结果]
语音合成 (TTS)
  ↓ [音频]
播放器 (Player)
  ↓
用户听到回复
```

### 2. 音乐播放流程

```
用户: "我想听歌"
  ↓
感知层: 识别文本
  ↓
编排层: 解析意图
  ↓
对话层: LLM 判断 → 调用 list_music_categories
  ↓
任务层: 执行工具
  ↓
音乐工具: 返回类别列表
  ↓
TTS: 播报类别
  ↓
用户: "流行" / "留学" (谐音)
  ↓
感知层: 识别文本
  ↓
编排层: 解析意图
  ↓
对话层: LLM 判断 → 调用 list_songs_in_category("留学")
  ↓
任务层: 执行工具
  ↓
音乐工具: 谐音修正 "留学" → "流行"，返回歌单
  ↓
TTS: 播报歌单
  ↓
用户: "1" / "心墙"
  ↓
感知层: 识别文本
  ↓
编排层: 解析意图
  ↓
对话层: LLM 判断 → 调用 play_music("1")
  ↓
任务层: 执行工具
  ↓
音乐工具: 播放歌曲
  ↓
用户: "暂停"
  ↓
感知层: 快速检测 → 音乐控制命令
  ↓
编排层: 直接映射 → "暂停"
  ↓
对话层: LLM 判断 → 调用 pause_music()
  ↓
任务层: 执行工具
  ↓
音乐工具: 暂停播放
```

### 3. 录音时音量控制流程

```
音乐播放中
  ↓
录音器: 开始监听
  ↓
检测到说话
  ↓
录音器: 降低音乐音量到 10%
  ↓
录音器: 录音
  ↓
录音结束
  ↓
录音器: 恢复音乐音量到 100%
  ↓
继续播放音乐
```

## 核心组件

### 1. PerceptionAgent (感知层)

**职责**:
- 唤醒词监听
- 语音识别
- 事件分类
- 快速命令检测

**关键方法**:
- `listen_for_wake()`: 主循环
- `_is_wake_word()`: 唤醒词检测
- `_classify_event()`: 事件分类
- `_detect_music_command()`: 音乐控制命令检测
- `_is_goodbye_intent()`: 告别意图检测

**特性**:
- 谐音匹配（小助手、笑助手、晓助手）
- 模糊匹配（允许1个字不匹配）
- 快速命令检测（暂停、下一首等）

### 2. OrchestratorAgent (编排层)

**职责**:
- 协调对话层和任务层
- 解析 ACTION 格式
- 处理工具调用

**关键方法**:
- `handle()`: 处理用户输入
- `_parse_action()`: 解析 ACTION
- `_execute_tool()`: 执行工具

**ACTION 格式**:
```
[ACTION:工具名:参数]
```

### 3. DialogueAgent (对话层)

**职责**:
- LLM 交互
- 对话历史管理
- 回复生成

**关键方法**:
- `chat()`: 发送消息到 LLM
- `_build_messages()`: 构建消息列表

### 4. TaskAgent (任务层)

**职责**:
- 工具注册
- 工具执行
- 参数解析

**关键方法**:
- `register_tool()`: 注册工具
- `execute_tool()`: 执行工具
- `list_tools()`: 列出所有工具

### 5. VoiceBot (语音机器人)

**职责**:
- 统一的语音 I/O 接口
- 录音、播放、TTS、ASR

**关键方法**:
- `record_until_silence()`: 录音直到静音
- `recognize_speech()`: 语音识别
- `tts_synthesize()`: 语音合成
- `play_audio()`: 播放音频
- `play_audio_interruptible()`: 可打断播放

### 6. Recorder (录音器)

**职责**:
- 流式录音
- 音量检测
- 音乐音量控制

**关键方法**:
- `record_until_silence()`: 录音直到静音
- `is_speech()`: 检测是否有语音
- `_lower_music_volume()`: 降低音乐音量
- `_restore_music_volume()`: 恢复音乐音量

**特性**:
- 环境噪音自动校准
- 只在检测到说话时降低音量
- 使用 try-finally 确保音量恢复

## 工具系统

### 工具注册

```python
task_agent.register_tool(
    name="play_music",
    description="播放指定的歌曲（参数：歌曲序号或名称）",
    function=play_music
)
```

### 工具调用

```python
# LLM 返回
response = "[ACTION:play_music:1]"

# 编排层解析
tool_name = "play_music"
params = "1"

# 任务层执行
result = task_agent.execute_tool(tool_name, params)
```

### 工具列表

| 工具名 | 功能 | 参数 |
|--------|------|------|
| list_music_categories | 列出音乐类别 | 无 |
| list_songs_in_category | 列出歌曲 | 类别名/序号 |
| play_music | 播放歌曲 | 歌曲名/序号 |
| pause_music | 暂停播放 | 无 |
| resume_music | 继续播放 | 无 |
| stop_music | 停止播放 | 无 |
| play_next_song | 下一首 | 无 |
| play_previous_song | 上一首 | 无 |
| query_news | 查询新闻 | 无 |
| get_news_detail | 获取新闻详情 | 序号 |
| get_weather | 查询天气 | 城市名（可选） |
| search_recipe_by_name | 查询菜谱 | 菜名 |
| query_beijing_time | 查询时间 | 无 |
| query_date_info | 查询日期 | 日期描述 |

## 状态管理

### 音乐播放器状态

```python
_player_state = {
    "initialized": False,      # 是否已初始化
    "playing": False,          # 是否正在播放
    "current_song": None,      # 当前歌曲名
    "current_category": None,  # 当前类别
    "channel": None,           # 音频通道
    "song_list": [],          # 当前歌单
    "category_list": []       # 类别列表
}
```

### 菜谱状态

```python
_recipe_state = {
    "current_recipe": None,    # 当前菜谱
    "current_step": 0,         # 当前步骤
    "in_cooking": False        # 是否正在做菜
}
```

### 新闻状态

```python
_news_state = {
    "current_source": 0,       # 当前新闻源索引
    "news_list": [],          # 新闻列表
    "current_page": 0         # 当前页码
}
```

## 配置系统

### 系统提示词结构

```python
SYSTEM_PROMPT = """
你是一个善解人意、主动热心的助手。

可用操作：
{tools_description}

重要规则：
- 只使用工具列表中的工具
- 格式：[ACTION:工具名:参数]
- 理解上下文
- 音乐播放流程：...

示例：
用户：我想听歌
你：[ACTION:list_music_categories:]

用户：流行
你：[ACTION:list_songs_in_category:流行]

用户：1
你：[ACTION:play_music:1]
"""
```

### 配置参数

```python
# API 配置
API_KEY = "..."
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen3-8B"

# 对话配置
TEMPERATURE = 0.7
MAX_TOKENS = 2000

# 唤醒词配置
WAKE_WORD = "小助手"
NO_RESPONSE_TIMEOUT = 60  # 秒
```

## 优化特性

### 1. 谐音修正

**位置**: 工具层（`tools/music_tool.py`）

**映射表**:
```python
homophone_map = {
    "留学": "流行",
    "刘星": "流行",
    "古点": "古典",
    "要滚": "摇滚",
    # ...
}
```

**优势**:
- 保留上下文
- LLM 可以正确判断意图
- 易于维护

### 2. 快速命令检测

**位置**: 感知层（`agents/perception_agent.py`）

**检测命令**:
- 暂停: 暂停、停一下、停下
- 继续: 继续、继续播放、播放
- 停止: 停止、别播了、不听了
- 下一首: 下一首、换歌、切歌
- 上一首: 上一首、前一首

**优势**:
- 高优先级
- 快速响应
- 支持谐音

### 3. 音量自动控制

**位置**: 录音器（`voice/recorder.py`）

**流程**:
1. 开始监听（音量不变）
2. 检测到说话 → 降低音量到 10%
3. 录音
4. 录音结束 → 恢复音量到 100%

**优势**:
- 只在必要时降低音量
- 减少音量变化次数
- 提升用户体验

### 4. 可打断播放

**位置**: 播放器（`voice/player.py`）

**实现**:
```python
def play_interruptible(audio_data, check_interrupt_callback):
    while playing:
        if check_interrupt_callback():
            stop_playing()
            return False
    return True
```

**应用场景**:
- 新闻播报
- 长文本播放

## 错误处理

### 1. 工具调用失败

```python
try:
    result = tool_function(params)
except Exception as e:
    return f"抱歉，执行出错：{str(e)}"
```

### 2. LLM 调用失败

```python
try:
    response = llm_client.chat(messages)
except Exception as e:
    return "抱歉，我现在无法回复，请稍后再试。"
```

### 3. 语音识别失败

```python
if not text:
    print("⚠️  识别失败或无内容")
    continue
```

## 性能优化

### 1. 本地 Whisper 模型

- 使用 small 模型
- 平衡准确性和速度
- 无需网络连接

### 2. 独立音频通道

- 音乐使用 Channel(7)
- TTS 使用 mixer.music
- 避免冲突

### 3. 环境噪音校准

- 启动时自动校准
- 动态调整阈值
- 减少误触发

## 安全性

### 1. 内容审核

- SafetyAgent 负责
- 敏感信息过滤
- 不当内容拦截

### 2. API Key 保护

- 不提交到 Git
- 使用环境变量
- 定期更换

### 3. 用户隐私

- 不记录敏感信息
- 本地语音识别
- 最小化数据传输

## 扩展性

### 添加新工具

1. 创建工具文件
2. 实现工具函数
3. 注册工具
4. 更新系统提示词

### 添加新 Agent

1. 继承 BaseAgent
2. 实现必要方法
3. 集成到主程序

### 添加新功能

1. 设计功能流程
2. 实现核心逻辑
3. 添加测试
4. 编写文档

## 测试策略

### 单元测试

- 测试单个工具
- 测试单个方法
- 模拟输入输出

### 集成测试

- 测试完整流程
- 测试多个组件交互
- 真实场景模拟

### 性能测试

- 响应时间
- 内存占用
- CPU 使用率

## 部署建议

### 开发环境

```bash
python main_voice.py
```

### 生产环境

- 使用 systemd 管理
- 日志记录
- 错误监控
- 自动重启

## 维护指南

### 日志管理

- 记录关键操作
- 记录错误信息
- 定期清理日志

### 模型更新

- 定期更新 Whisper 模型
- 测试新模型性能
- 平滑迁移

### 依赖更新

- 定期更新依赖
- 测试兼容性
- 记录变更

## 总结

这是一个模块化、可扩展的语音助手系统，采用多 Agent 架构，支持丰富的功能。通过合理的分层设计和优化策略，实现了高效、准确、用户友好的语音交互体验。
