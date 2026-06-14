"""
语音识别模块（ASR）
支持流式识别和批量识别
"""

import io
import requests
import wave


class ASRClient:
    """语音识别客户端"""
    
    def __init__(self, provider="sensevoice", api_key=None):
        """
        初始化 ASR 客户端
        
        Args:
            provider: 提供商 ("sensevoice", "whisper", "local_whisper")
            api_key: API 密钥
        """
        self.provider = provider
        self.api_key = api_key
        
        if provider == "local_whisper":
            self._init_local_whisper()
    
    def _init_local_whisper(self):
        """初始化本地 Whisper 模型"""
        try:
            import whisper
            import os
            
            # 模型保存在项目的 models 文件夹
            models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
            
            print("🔄 加载本地 Whisper 模型...")
            # 使用 base 模型，精度和速度平衡
            self.model = whisper.load_model("small", download_root=models_dir)
            print("✅ 模型加载完成（small 模型）")
        except ImportError:
            print("❌ 请安装 whisper: pip install openai-whisper")
            raise
    
    def recognize(self, audio_data, sample_rate=16000):
        """
        识别音频（批量）
        
        Args:
            audio_data: 音频数据（bytes）
            sample_rate: 采样率
            
        Returns:
            str: 识别的文字
        """
        if self.provider == "sensevoice":
            return self._recognize_sensevoice_api(audio_data, sample_rate)
        elif self.provider == "whisper":
            return self._recognize_whisper_api(audio_data, sample_rate)
        elif self.provider == "local_whisper":
            return self._recognize_local_whisper(audio_data, sample_rate)
        else:
            raise ValueError(f"不支持的提供商: {self.provider}")
    
    def _recognize_sensevoice_api(self, audio_data, sample_rate, max_retries=3):
        """使用硅基流动 SenseVoice API 识别"""
        if not self.api_key:
            raise ValueError("SenseVoice API 需要 API Key")
        
        # 创建 WAV 格式的内存文件
        audio_file = self._create_wav_buffer(audio_data, sample_rate)
        audio_file.name = "audio.wav"
        
        # 调用硅基流动 API
        url = "https://api.siliconflow.cn/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        files = {"file": audio_file}
        data = {
            "model": "FunAudioLLM/SenseVoiceSmall",
            "language": "zh"
        }
        
        # 重试机制
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    url, 
                    headers=headers, 
                    files=files, 
                    data=data,
                    timeout=60  # 增加到 60 秒
                )
                
                if response.status_code == 200:
                    result = response.json()
                    text = result.get("text", "")
                    
                    # SenseVoice 可能返回情绪信息
                    emotion = result.get("emotion")
                    if emotion:
                        print(f"😊 检测到情绪: {emotion}")
                    
                    return text
                else:
                    print(f"❌ API 错误: {response.status_code}")
                    print(f"响应: {response.text}")
                    
                    if attempt < max_retries - 1:
                        print(f"🔄 重试 ({attempt + 1}/{max_retries})...")
                        continue
                    return None
                    
            except requests.exceptions.Timeout:
                print(f"⏱️  请求超时")
                if attempt < max_retries - 1:
                    print(f"🔄 重试 ({attempt + 1}/{max_retries})...")
                    # 重新创建文件对象
                    audio_file = self._create_wav_buffer(audio_data, sample_rate)
                    audio_file.name = "audio.wav"
                    files = {"file": audio_file}
                    continue
                else:
                    print("❌ 多次重试后仍然超时")
                    return None
                    
            except Exception as e:
                print(f"❌ 识别错误: {e}")
                if attempt < max_retries - 1:
                    print(f"🔄 重试 ({attempt + 1}/{max_retries})...")
                    continue
                return None
        
        return None
    
    def _recognize_whisper_api(self, audio_data, sample_rate):
        """使用 Whisper API 识别"""
        if not self.api_key:
            raise ValueError("Whisper API 需要 API Key")
        
        # 创建 WAV 格式的内存文件
        audio_file = self._create_wav_buffer(audio_data, sample_rate)
        audio_file.name = "audio.wav"
        
        # 调用 API
        url = "https://api.openai.com/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        files = {"file": audio_file}
        data = {
            "model": "whisper-1",
            "language": "zh"  # 中文
        }
        
        try:
            response = requests.post(
                url, 
                headers=headers, 
                files=files, 
                data=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()["text"]
            else:
                print(f"❌ API 错误: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ 识别错误: {e}")
            return None
    
    def _recognize_local_whisper(self, audio_data, sample_rate):
        """使用本地 Whisper 识别"""
        import numpy as np
        
        # 转换为 numpy 数组并归一化
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        audio_array = audio_array.astype(np.float32) / 32768.0
        
        # 音频预处理：降噪和归一化
        audio_array = self._preprocess_audio(audio_array)
        
        # 识别（优化参数）
        result = self.model.transcribe(
            audio_array,
            language="zh",
            fp16=False,
            initial_prompt="以下是普通话的句子。",  # 提示词，提高中文识别率
            condition_on_previous_text=False,  # 避免幻觉
            temperature=0.0,  # 使用贪婪解码，更准确
            compression_ratio_threshold=2.4,  # 过滤低质量输出
            logprob_threshold=-1.0,  # 过滤低置信度输出
            no_speech_threshold=0.6,  # 静音检测阈值
            word_timestamps=False  # 不需要词级时间戳，加快速度
        )
        
        return result["text"]
    
    def _preprocess_audio(self, audio_array):
        """音频预处理：降噪和归一化"""
        import numpy as np
        
        # 1. 去除直流分量
        audio_array = audio_array - np.mean(audio_array)
        
        # 2. 归一化到 [-1, 1]
        max_val = np.abs(audio_array).max()
        if max_val > 0:
            audio_array = audio_array / max_val
        
        # 3. 简单的高通滤波（去除低频噪音）
        # 使用一阶差分近似高通滤波
        if len(audio_array) > 1:
            audio_filtered = np.diff(audio_array, prepend=audio_array[0])
            # 混合原始信号和滤波信号
            audio_array = 0.7 * audio_array + 0.3 * audio_filtered
        
        return audio_array
    
    def _create_wav_buffer(self, audio_data, sample_rate):
        """创建 WAV 格式的内存缓冲区"""
        buffer = io.BytesIO()
        
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(1)  # 单声道
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data)
        
        buffer.seek(0)
        return buffer
    
    def recognize_stream(self, audio_chunks, sample_rate=16000):
        """
        流式识别（实时显示部分结果）
        
        Args:
            audio_chunks: 音频块生成器
            sample_rate: 采样率
            
        Yields:
            str: 部分识别结果
        """
        # 累积音频数据
        accumulated_data = b''
        chunk_count = 0
        
        for chunk in audio_chunks:
            accumulated_data += chunk
            chunk_count += 1
            
            # 每累积一定量的数据，进行一次识别
            if chunk_count % 10 == 0:  # 每 10 个块识别一次
                text = self.recognize(accumulated_data, sample_rate)
                if text:
                    yield text
        
        # 最后识别一次完整的音频
        final_text = self.recognize(accumulated_data, sample_rate)
        if final_text:
            yield final_text
