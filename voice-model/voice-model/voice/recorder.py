"""
录音模块
支持流式录音和简单的音量检测
"""

import pyaudio
import collections
import numpy as np


class StreamRecorder:
    """流式录音器"""
    
    def __init__(self, sample_rate=16000, chunk_duration_ms=100):
        """
        初始化录音器
        
        Args:
            sample_rate: 采样率（Hz）
            chunk_duration_ms: 每个音频块的时长（毫秒）
        """
        self.sample_rate = sample_rate
        self.chunk_duration_ms = chunk_duration_ms
        self.chunk_size = int(sample_rate * chunk_duration_ms / 1000)
        
        # 音量阈值（用于检测说话）
        self.volume_threshold = 600  # 统一阈值
        self.auto_calibrated = False  # 是否已自动校准
        
        # PyAudio
        self.audio = pyaudio.PyAudio()
        self.stream = None
    
    def start_stream(self):
        """启动音频流"""
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        print("🎤 录音流已启动")
        
        # 首次启动时自动校准环境噪音
        if not self.auto_calibrated:
            self.calibrate_noise_level()
    
    def calibrate_noise_level(self, duration=1.0):
        """
        自动校准环境噪音水平
        
        Args:
            duration: 校准时长（秒）
        """
        print("🔧 正在校准环境噪音水平，请保持安静...")
        
        volumes = []
        chunks_to_read = int(duration * 1000 / self.chunk_duration_ms)
        
        for _ in range(chunks_to_read):
            chunk = self.read_chunk()
            audio_data = np.frombuffer(chunk, dtype=np.int16)
            volume = np.sqrt(np.mean(audio_data.astype(np.float64)**2))
            volumes.append(volume)
        
        # 计算平均噪音水平
        avg_noise = np.mean(volumes)
        max_noise = np.max(volumes)
        
        # 设置阈值为噪音水平的 2.5 倍（确保能区分说话和噪音）
        self.volume_threshold = max(avg_noise * 2.5, max_noise * 1.5, 600)
        
        self.auto_calibrated = True
        print(f"✅ 校准完成！环境噪音: {avg_noise:.1f}, 检测阈值: {self.volume_threshold:.1f}")
    
    def stop_stream(self):
        """停止音频流"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.audio.terminate()
        print("🎤 录音流已停止")
    
    def read_chunk(self):
        """
        读取一个音频块
        
        Returns:
            bytes: 音频数据
        """
        if not self.stream:
            raise RuntimeError("音频流未启动，请先调用 start_stream()")
        
        return self.stream.read(self.chunk_size, exception_on_overflow=False)
    
    def is_speech(self, chunk, debug=False):
        """
        检测音频块是否包含语音（基于音量）
        
        Args:
            chunk: 音频数据（bytes）
            debug: 是否显示调试信息
            
        Returns:
            bool: 是否包含语音
        """
        try:
            # 转换为 numpy 数组
            audio_data = np.frombuffer(chunk, dtype=np.int16)
            
            # 计算音量（RMS），使用 float64 避免溢出
            volume = np.sqrt(np.mean(audio_data.astype(np.float64)**2))
            
            # 调试模式：显示当前音量
            if debug:
                print(f"📊 当前音量: {volume:.1f} (阈值: {self.volume_threshold:.1f})")
            
            # 判断是否超过阈值
            return volume > self.volume_threshold
        except:
            return False
    
    def record_until_silence(self, 
                            silence_duration=1.5,
                            max_duration=10,
                            pre_speech_buffer=0.5,
                            debug=False,
                            min_speech_duration=0.5):
        """
        录音直到检测到静音
        
        Args:
            silence_duration: 静音持续时长（秒）
            max_duration: 最大录音时长（秒）
            pre_speech_buffer: 开始说话前的缓冲时长（秒）
            debug: 是否显示调试信息（显示实时音量）
            min_speech_duration: 最小说话时长（秒），避免误触发
            
        Returns:
            bytes: 完整的音频数据
        """
        if not self.stream:
            self.start_stream()
        
        # 音量控制标志
        music_volume_lowered = False
        
        try:
            # 缓冲区
            pre_buffer_size = int(pre_speech_buffer * 1000 / self.chunk_duration_ms)
            pre_buffer = collections.deque(maxlen=pre_buffer_size)
            
            # 录音数据
            frames = []
            
            # 状态
            is_speaking = False
            silence_chunks = 0
            speech_chunks = 0  # 记录说话的块数
            silence_threshold = int(silence_duration * 1000 / self.chunk_duration_ms)
            min_speech_chunks = int(min_speech_duration * 1000 / self.chunk_duration_ms)
            max_chunks = int(max_duration * 1000 / self.chunk_duration_ms)
            chunk_count = 0
            
            print("🎤 等待说话...")
            
            while chunk_count < max_chunks:
                chunk = self.read_chunk()
                chunk_count += 1
                
                # 检测是否有语音
                has_speech = self.is_speech(chunk, debug=debug)
                
                if not is_speaking:
                    # 还没开始说话，保存到预缓冲区
                    pre_buffer.append(chunk)
                    
                    if has_speech:
                        # 检测到说话开始 - 此时才降低音乐音量
                        music_volume_lowered = self._lower_music_volume()
                        
                        is_speaking = True
                        speech_chunks = 1
                        print("🎤 检测到说话，开始录音...")
                        
                        # 添加预缓冲区的数据
                        frames.extend(pre_buffer)
                        frames.append(chunk)
                else:
                    # 正在说话
                    frames.append(chunk)
                    
                    if has_speech:
                        # 还在说话，重置静音计数
                        silence_chunks = 0
                        speech_chunks += 1
                    else:
                        # 检测到静音
                        silence_chunks += 1
                        
                        # 只有说话时长足够长，才允许结束录音
                        if silence_chunks >= silence_threshold and speech_chunks >= min_speech_chunks:
                            # 静音时间足够长，结束录音
                            print(f"🎤 检测到静音，录音结束（录制了 {speech_chunks * self.chunk_duration_ms / 1000:.1f} 秒）")
                            break
            
            if not is_speaking:
                print("⚠️  未检测到说话")
                return None
            
            # 检查录音时长是否足够
            if speech_chunks < min_speech_chunks:
                print(f"⚠️  录音时长太短（{speech_chunks * self.chunk_duration_ms / 1000:.1f} 秒），可能是误触发")
                return None
            
            # 合并所有音频块
            audio_data = b''.join(frames)
            print(f"✅ 录音完成，共 {len(audio_data)} 字节")
            return audio_data
        
        finally:
            # 恢复音乐音量（只有降低过才恢复）
            if music_volume_lowered:
                self._restore_music_volume()
    
    def record_fixed_duration(self, duration=5):
        """
        录音固定时长
        
        Args:
            duration: 录音时长（秒）
            
        Returns:
            bytes: 音频数据
        """
        if not self.stream:
            self.start_stream()
        
        print(f"🎤 录音 {duration} 秒...")
        
        frames = []
        chunks_to_record = int(duration * 1000 / self.chunk_duration_ms)
        
        for _ in range(chunks_to_record):
            chunk = self.read_chunk()
            frames.append(chunk)
        
        print("✅ 录音完成")
        
        audio_data = b''.join(frames)
        return audio_data

    def is_speaking(self):
        """
        检测当前是否有人在说话（非阻塞）
        
        Returns:
            bool: 是否有人在说话
        """
        try:
            if not self.stream:
                return False
            
            # 读取一个音频块（非阻塞）
            chunk = self.stream.read(self.chunk_size, exception_on_overflow=False)
            
            # 检测是否有语音
            return self.is_speech(chunk, debug=False)
        except:
            return False
    
    def quick_record_for_interrupt(self, duration=1.0):
        """
        快速录音用于打断检测（非阻塞，固定时长）
        自动降低和恢复播放音量
        
        Args:
            duration: 录音时长（秒）
            
        Returns:
            bytes: 音频数据，如果失败返回 None
        """
        music_volume_lowered = False
        
        try:
            if not self.stream:
                return None
            
            # 降低播放音量
            music_volume_lowered = self._lower_music_volume()
            
            frames = []
            chunks_to_record = int(duration * 1000 / self.chunk_duration_ms)
            
            for _ in range(chunks_to_record):
                chunk = self.stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(chunk)
            
            audio_data = b''.join(frames)
            return audio_data
        except:
            return None
        finally:
            # 恢复播放音量
            if music_volume_lowered:
                self._restore_music_volume()

    def _lower_music_volume(self):
        """
        降低音乐和 TTS 播放音量（录音时）
        
        Returns:
            bool: 是否有音频正在播放
        """
        volume_lowered = False
        
        # 1. 降低音乐音量
        try:
            import pygame
            from tools.music_tool import _player_state
            
            # 检查音乐是否正在播放
            if _player_state.get("playing") and _player_state.get("channel"):
                channel = _player_state["channel"]
                
                # 保存原始音量
                if not hasattr(self, '_original_music_volume'):
                    self._original_music_volume = channel.get_volume()
                
                # 降低音量到 5%
                channel.set_volume(0.01)
                print("🔉 录音时自动降低音乐音量")
                volume_lowered = True
        except Exception as e:
            # 如果出错，忽略（可能音乐模块未加载）
            pass
        
        # 2. 降低 TTS 播放音量（pygame.mixer.music）
        try:
            import pygame
            
            # 检查 pygame.mixer.music 是否正在播放
            if pygame.mixer.music.get_busy():
                # 保存原始音量
                if not hasattr(self, '_original_tts_volume'):
                    self._original_tts_volume = pygame.mixer.music.get_volume()
                
                # 降低音量到 5%
                pygame.mixer.music.set_volume(0.01)
                print("🔉 录音时自动降低 TTS 播放音量")
                volume_lowered = True
        except Exception as e:
            # 如果出错，忽略
            pass
        
        return volume_lowered

    def _restore_music_volume(self):
        """
        恢复音乐和 TTS 播放音量（录音结束后）
        """
        # 1. 恢复音乐音量
        try:
            import pygame
            from tools.music_tool import _player_state
            
            # 恢复音量
            if _player_state.get("playing") and _player_state.get("channel"):
                channel = _player_state["channel"]
                
                # 恢复原始音量
                if hasattr(self, '_original_music_volume'):
                    channel.set_volume(self._original_music_volume)
                    print("🔊 录音结束，恢复音乐音量")
                    delattr(self, '_original_music_volume')
        except Exception as e:
            # 如果出错，忽略
            pass
        
        # 2. 恢复 TTS 播放音量
        try:
            import pygame
            
            # 恢复音量
            if pygame.mixer.music.get_busy():
                # 恢复原始音量
                if hasattr(self, '_original_tts_volume'):
                    pygame.mixer.music.set_volume(self._original_tts_volume)
                    print("🔊 录音结束，恢复 TTS 播放音量")
                    delattr(self, '_original_tts_volume')
        except Exception as e:
            # 如果出错，忽略
            pass
