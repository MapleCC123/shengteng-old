import os
import sys
print("正在导入库...")

# 尝试导入基础库
try:
    import json
    import random
    import threading
    import queue
    import time
    from openai import OpenAI
    import pyaudio
    from vosk import Model, KaldiRecognizer
    from flask import Flask, request, jsonify
    print("基础库导入成功")
except Exception as e:
    print(f"基础库导入失败: {e}")
    sys.exit(1)

# 尝试导入情绪检测相关库
try:
    import cv2
    import numpy as np
    print("CV库导入成功")
except ImportError:
    print("提示: 未安装opencv-python库，无法使用情绪检测功能")

# 尝试导入requests库用于云端调用
try:
    import requests
    import base64
    from PIL import Image
    import io
    has_requests = True
    print("requests库导入成功")
except ImportError:
    has_requests = False
    print("提示: 未安装requests库，无法使用云端情绪检测功能。请运行 'pip install requests pillow' 安装")

# 云端情绪检测服务地址
EMOTION_API_URL = "http://localhost:5000/predict"

# 初始化Flask应用
app = Flask(__name__)

# 创建语音播报队列
speech_queue = queue.Queue()

# 语音播报线程锁
speech_lock = threading.Lock()

# 正在播报标志
is_speaking = False

# 播报完成事件
speech_done_event = threading.Event()

# 情绪检测相关变量
emotion_api_available = False
emotion_thread = None
emotion_running = False
last_emotion_check_time = 0
EMOTION_CHECK_INTERVAL = 600  # 10分钟，单位秒

# 聊天状态变量
is_active = False
last_activity_time = time.time()

# 初始化情绪识别服务
def init_emotion_model():
    global emotion_api_available
    print("开始初始化情绪识别服务...")
    if has_requests:
        try:
            # 测试云端API连接
            print(f"测试云端情绪检测服务: {EMOTION_API_URL}")
            # 创建一个合适大小的测试图像（224x224，ViT模型常用输入尺寸）
            test_image = Image.new('RGB', (224, 224), color='black')
            buffer = io.BytesIO()
            test_image.save(buffer, format="JPEG")
            image_bytes = buffer.getvalue()
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            
            # 发送POST测试请求
            payload = {'image': image_base64}
            test_response = requests.post(EMOTION_API_URL, json=payload, timeout=10)
            
            if test_response.status_code == 200:
                emotion_api_available = True
                print("云端情绪检测服务连接成功")
            else:
                emotion_api_available = False
                print(f"云端情绪检测服务连接失败，状态码: {test_response.status_code}")
                print(f"响应内容: {test_response.text}")
        except Exception as e:
            emotion_api_available = False
            print(f"云端情绪检测服务连接失败: {e}")
    else:
        emotion_api_available = False
        print("未安装requests库，无法使用云端情绪检测功能")

# 情绪检测线程
class EmotionThread(threading.Thread):
    def run(self):
        global emotion_running, last_emotion_check_time
        while emotion_running:
            current_time = time.time()
            # 检查是否到了检测时间
            if current_time - last_emotion_check_time >= EMOTION_CHECK_INTERVAL:
                print("开始情绪检测...")
                # 调用情绪检测函数，返回是否检测到伤心情绪
                is_sad_detected = detect_emotion()
                # 如果检测到伤心情绪，进入10分钟冷却
                if is_sad_detected:
                    print("检测到伤心情绪，进入10分钟冷却期")
                    last_emotion_check_time = current_time
                else:
                    # 如果没有检测到伤心情绪，等待5秒后再次检测
                    print("未检测到伤心情绪，5秒后再次检测")
                    last_emotion_check_time = current_time - EMOTION_CHECK_INTERVAL + 5
            # 每1秒检查一次
            time.sleep(1)

# 情绪检测函数
def detect_emotion():
    global is_active
    is_sad_detected = False
    if not emotion_api_available:
        return is_sad_detected
    
    # 打开摄像头
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("无法打开摄像头")
        return is_sad_detected
    
    # 捕获一帧图像
    ret, frame = cap.read()
    if not ret:
        print("无法捕获图像")
        cap.release()
        return is_sad_detected
    
    # 转换图像为base64编码
    try:
        # 将OpenCV图像转换为PIL图像
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_frame)
        
        # 保存到内存流
        buffer = io.BytesIO()
        pil_image.save(buffer, format="JPEG")
        image_bytes = buffer.getvalue()
        
        # 编码为base64
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # 发送请求到云端API
        payload = {'image': image_base64}
        response = requests.post(EMOTION_API_URL, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            emotion_label = result.get('emotion', 'unknown')
            emotion_score = result.get('confidence', 0.0)
            
            print(f"检测到情绪: {emotion_label} (置信度: {emotion_score:.2f})")
            
            # 如果检测到伤心情绪且聊天未激活
            if emotion_label == "sad" and emotion_score > 0.5 and not is_active:
                print("检测到伤心情绪，激活聊天并进行安慰")
                # 激活聊天
                is_active = True
                # 播放安慰语音
                comfort_message = "我看您似乎有些不开心，有什么我可以帮助您的吗？"
                speech_queue.put(comfort_message)
                # 等待播报完成
                while is_speaking:
                    time.sleep(0.5)
                is_sad_detected = True
        else:
            print(f"云端API调用失败，状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
        
    except Exception as e:
        print(f"情绪检测出错: {e}")
    finally:
        # 释放摄像头
        cap.release()
    
    return is_sad_detected

# 初始化播报线程
class SpeechThread(threading.Thread):
    def run(self):
        global is_speaking
        while True:
            # 从队列中获取待播报的文本
            text = speech_queue.get()
            if text is None:
                break
            
            # 清除播报完成事件
            speech_done_event.clear()
            
            # 获取锁，确保同一时间只有一个播报
            with speech_lock:
                is_speaking = True
                speak(text)
                is_speaking = False
            
            # 设置播报完成事件
            speech_done_event.set()
            
            # 标记任务完成
            speech_queue.task_done()

# 启动播报线程
speech_thread = SpeechThread()
speech_thread.daemon = True
speech_thread.start()

# 尝试导入音乐播放库
try:
    from playsound3 import playsound
    has_sound = True
except ImportError:
    try:
        import winsound
        has_sound = True
    except ImportError:
        try:
            import os
            has_sound = True
        except:
            has_sound = False
            print("提示: 无法播放音乐")

# 尝试导入语音合成库
try:
    import edge_tts
    import asyncio
    has_tts = True
except ImportError:
    try:
        import pyttsx3
        has_tts = True
        print("提示: 未安装edge-tts库，使用pyttsx3作为替代。请运行 'pip install edge-tts' 安装edge-tts")
    except ImportError:
        has_tts = False
        print("提示: 未安装语音合成库，无法使用语音播放功能。请运行 'pip install edge-tts' 安装")

# 初始化VOSK语音识别模型
model_path = "vosk-model-small-cn-0.22"
if not os.path.exists(model_path):
    print(f"错误: 未找到语音模型文件 {model_path}")
    sys.exit(1)

model = Model(model_path)
recognizer = KaldiRecognizer(model, 16000)

# 初始化OpenAI客户端
client = OpenAI(
    api_key="sk-eda332c5a8684abab844209b85c1aca9",  # 直接使用用户提供的API密钥
    base_url="https://api.deepseek.com"  # DeepSeek API基础URL
)

async def speak_edge_tts(text):
    """使用edge-tts播放文本语音"""
    try:
        import pygame
        import io
        
        # 初始化pygame音频
        pygame.mixer.init()
        
        # 创建Communicate对象
        communicate = edge_tts.Communicate(text, "zh-CN-YunxiNeural")
        
        # 流式获取音频数据
        audio_data = b""
        async for chunk in communicate.stream():
            if "data" in chunk:
                audio_data += chunk["data"]
        
        # 播放音频
        if audio_data:
            # 创建内存流
            audio_stream = io.BytesIO(audio_data)
            # 加载音频
            pygame.mixer.music.load(audio_stream)
            # 播放
            pygame.mixer.music.play()
            # 等待播放完成
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
    except ImportError:
        # 如果pygame未安装，使用回退方法
        try:
            communicate = edge_tts.Communicate(text, "zh-CN-YunxiNeural")
            await communicate.save("temp_speech.mp3")
            # 播放生成的音频文件
            if 'playsound' in sys.modules:
                playsound("temp_speech.mp3")
            elif 'winsound' in sys.modules:
                winsound.PlaySound("temp_speech.mp3", winsound.SND_FILENAME)
            else:
                if os.name == 'nt':
                    os.system(f'start "" "temp_speech.mp3"')
                else:
                    os.system(f'open "temp_speech.mp3"')
            # 清理临时文件
            if os.path.exists("temp_speech.mp3"):
                os.remove("temp_speech.mp3")
        except Exception as e:
            print(f"edge-tts语音播放错误: {e}")
    except Exception as e:
        print(f"edge-tts语音播放错误: {e}")


def speak(text):
    """播放文本语音"""
    if has_tts:
        try:
            # 优先使用edge-tts
            if 'edge_tts' in sys.modules:
                asyncio.run(speak_edge_tts(text))
            # 回退到pyttsx3
            else:
                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()
        except Exception as e:
            print(f"语音播放错误: {e}")

@app.route('/reminder', methods=['POST'])
def handle_reminder():
    """处理用药提醒请求"""
    try:
        # 获取请求数据
        data = request.get_json()
        
        # 验证数据
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        if "userId" not in data or "message" not in data:
            return jsonify({"error": "缺少必要字段"}), 400
        
        # 解析消息内容
        message = data["message"]
        parts = message.split()
        if len(parts) < 2:
            return jsonify({"error": "消息格式错误"}), 400
        
        drug_name = parts[0]
        dosage = " ".join(parts[1:])
        
        # 构建播报文本
        reminder_text = f"小助手提醒您，该吃药了，{drug_name} {dosage}"
        
        # 将播报任务加入队列
        speech_queue.put(reminder_text)
        
        print(f"收到用药提醒: {reminder_text}")
        
        return jsonify({"status": "success", "message": "提醒已接收"}), 200
        
    except Exception as e:
        print(f"处理提醒请求时出错: {e}")
        return jsonify({"error": str(e)}), 500

def get_music_files():
    """获取music文件夹中的所有MP3文件"""
    music_dir = "music"
    if not os.path.exists(music_dir):
        return []
    
    music_files = []
    for file in os.listdir(music_dir):
        if file.endswith(".mp3"):
            music_files.append(os.path.join(music_dir, file))
    return music_files

def play_random_music():
    """随机播放一首音乐"""
    music_files = get_music_files()
    if not music_files:
        print("没有找到音乐文件")
        return False
    
    selected_file = random.choice(music_files)
    print(f"正在播放: {os.path.basename(selected_file)}")
    
    try:
        if has_sound:
            # 尝试使用playsound3播放
            if 'playsound' in sys.modules:
                playsound(selected_file)
            # 回退到winsound播放
            elif 'winsound' in sys.modules:
                winsound.PlaySound(selected_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                # 尝试使用系统命令播放
                if os.name == 'nt':  # Windows
                    os.system(f'start "" "{selected_file}"')
                else:  # 其他系统
                    os.system(f'open "{selected_file}"')
            return True
        else:
            print("无法播放音乐")
            return False
    except Exception as e:
        print(f"播放音乐时出错: {e}")
        return False

def listen():
    """从麦克风获取语音输入并识别"""
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=16000,
                    input=True,
                    frames_per_buffer=8000)
    
    print("正在监听... (请说话)")
    
    while True:
        data = stream.read(4000)
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "").strip()
            if text:
                print(f"识别到: {text}")
                stream.stop_stream()
                stream.close()
                p.terminate()
                return text
    
    # 清理资源
    stream.stop_stream()
    stream.close()
    p.terminate()
    return ""


def run_flask():
    """运行Flask服务器"""
    app.run(host='0.0.0.0', port=5002, debug=False)


import time

def main():
    global is_active, last_activity_time
    print("=== DeepSeek 语音对话系统 ===")
    print("提示: 说 '小助手' 激活聊天，说 '退出' 或 '结束' 退出系统")
    print("用药提醒服务已启动，监听端口 5002")
    print("============================\n")
    
    # 启动Flask服务器线程
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    # 初始化情绪识别模型
    init_emotion_model()
    
    # 启动情绪检测线程
    global emotion_running, emotion_thread
    if emotion_api_available:
        print("情绪检测服务已启动，每10分钟检测一次")
        emotion_running = True
        emotion_thread = EmotionThread()
        emotion_thread.daemon = True
        emotion_thread.start()
    else:
        print("情绪检测服务未启动，云端API连接失败")
    
    # 初始化对话历史 - 设定为与独居老人的日常聊天场景
    messages = [
        {"role": "system", "content": "你是一个关心独居老人的贴心助手，说话温和亲切，使用简单易懂的语言。你会主动关心老人的身体状况、日常生活，提醒他们注意健康，给予温暖的陪伴和建议。你有耐心，会认真倾听老人的需求和感受，避免使用复杂的术语或话题。\n\n特别注意：\n1. 当用户请求听歌或播放音乐时，请在回复中包含'好的，为您播放一首音乐'这句话，以便系统能够自动播放音乐。\n2. 回复中不要使用带括号的描述性语言，如'（轻轻笑着）'这样的表述，直接使用正常的对话语言。\n3. 回复中使用'您'作为称呼，避免使用选择性的称呼如'爷爷/奶奶'，因为要进行语音输出，选择性称呼会听起来很奇怪。"}
    ]
    
    while True:
        # 检查是否超过30秒无活动
        if is_active and time.time() - last_activity_time > 30:
            print("30秒无活动，自动退出聊天")
            if has_tts:
                speech_queue.put("长时间未活动，已退出聊天，有事请叫我")
            is_active = False
            # 重置对话历史
            messages = [messages[0]]  # 只保留系统消息
        
        # 等待播报完成后再监听
        while is_speaking:
            time.sleep(0.5)
        
        # 获取语音输入
        user_input = listen()
        
        # 检查是否有输入
        if user_input:
            # 检查是否激活命令
            if "小助手" in user_input:
                print("已激活聊天")
                if has_tts:
                    speech_queue.put("我在")
                is_active = True
                last_activity_time = time.time()
                continue
            
            # 检查是否退出命令
            if user_input.lower() in ["退出", "结束", "exit", "quit"]:
                print("再见！")
                if has_tts:
                    speech_queue.put("再见，祝您生活愉快！")
                break
            
            # 只有在激活状态下才处理其他输入
            if is_active:
                # 过滤掉太短或可能是杂音的输入
                if len(user_input) < 2:  # 少于2个字符的输入可能是杂音
                    print("检测到可能的杂音，忽略输入")
                    continue
                
                # 检查是否为常见的无意义输入
                meaningless_inputs = ["嗯", "啊", "哦", "哈", "嗨", "嘿", "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这"]
                
                # 过滤掉纯无意义词组成的输入
                words = user_input.split()
                meaningful_words = [word for word in words if word not in meaningless_inputs]
                
                # 如果有效词少于2个，视为无意义输入
                if len(meaningful_words) < 2:
                    print("检测到无意义输入，忽略")
                    continue
                
                # 如果输入中重复的词过多，视为无意义输入
                if len(set(words)) < len(words) / 2:
                    print("检测到重复输入，忽略")
                    continue
                
                # 更新活动时间
                last_activity_time = time.time()
                
                # 添加用户消息到对话历史
                messages.append({"role": "user", "content": user_input})
                
                try:
                    # 发送请求到DeepSeek模型
                    response = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=messages,
                        stream=False
                    )
                    
                    # 获取模型响应
                    assistant_response = response.choices[0].message.content
                    
                    # 检查模型响应是否表示需要播放音乐
                    # 如果模型响应中包含播放音乐的确认，就播放音乐
                    music_triggers = ["好的，为您播放一首音乐", "为您播放一首音乐", "正在为您播放音乐", "播放音乐", "放歌", "听歌"]
                    is_music_request = any(trigger in assistant_response for trigger in music_triggers)
                    
                    if is_music_request:
                        # 只回复指定内容
                        music_response = "好的，为您播放一首音乐。"
                        # 显示响应
                        print(f"DeepSeek: {music_response}")
                        print()
                        
                        # 播放语音响应（使用队列）
                        if has_tts:
                            # 清除之前的事件
                            speech_done_event.clear()
                            # 将播报任务加入队列
                            speech_queue.put(music_response)
                            # 等待播报完成
                            speech_done_event.wait()
                            # 确保is_speaking标志也为False
                            while is_speaking:
                                time.sleep(0.1)
                        
                        # 播放音乐
                        play_random_music()
                        
                        # 添加响应到对话历史
                        messages.append({"role": "assistant", "content": music_response})
                    else:
                        # 显示模型响应
                        print(f"DeepSeek: {assistant_response}")
                        print()
                        
                        # 播放语音响应（使用队列）
                        if has_tts:
                            speech_queue.put(assistant_response)
                        
                        # 添加模型响应到对话历史
                        messages.append({"role": "assistant", "content": assistant_response})
                    
                except Exception as e:
                    print(f"错误: {e}")
                    print("请检查API密钥是否正确，或者网络连接是否正常")
                    print()

if __name__ == "__main__":
    main()