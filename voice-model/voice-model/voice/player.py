"""
音频播放模块
支持播放内存中的音频数据
"""

import io
import pygame
import threading


class AudioPlayer:
    """音频播放器"""
    
    def __init__(self):
        """初始化播放器"""
        pygame.mixer.init()
        self.is_playing = False
        self.default_volume = 0.7  # 默认音量 70%（降低音量减少回声）
    
    def set_volume(self, volume):
        """
        设置播放音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        self.default_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.default_volume)
    
    def play(self, audio_data):
        """
        播放音频（阻塞）
        
        Args:
            audio_data: 音频数据（bytes）
        """
        try:
            # 检查音频数据是否为空
            if not audio_data or len(audio_data) < 12:
                print("⚠️  音频数据为空或格式无效，跳过播放")
                return
            
            # 🔥 确保之前的音频已停止
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
                pygame.time.wait(100)  # 等待100ms确保停止
                
            # 创建内存文件对象
            audio_file = io.BytesIO(audio_data)
            
            # 🔥 卸载之前的音频
            pygame.mixer.music.unload()
            
            # 加载并播放
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.set_volume(self.default_volume)  # 设置音量
            pygame.mixer.music.play()
            
            self.is_playing = True
            
            # 等待播放完成
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            
            self.is_playing = False
            
        except Exception as e:
            print(f"❌ 播放错误: {e}")
            self.is_playing = False
    
    def play_async(self, audio_data):
        """
        异步播放音频（非阻塞）
        
        Args:
            audio_data: 音频数据（bytes）
        """
        thread = threading.Thread(target=self.play, args=(audio_data,))
        thread.daemon = True
        thread.start()
    
    def play_interruptible(self, audio_data, check_interrupt_callback=None):
        """
        播放音频（可打断）
        
        Args:
            audio_data: 音频数据（bytes）
            check_interrupt_callback: 检查是否需要打断的回调函数，返回 True 表示打断
            
        Returns:
            bool: True 表示播放完成，False 表示被打断
        """
        try:
            # 检查音频数据是否为空
            if not audio_data or len(audio_data) < 12:
                print("⚠️  音频数据为空或格式无效，跳过播放")
                return True
                
            # 创建内存文件对象
            audio_file = io.BytesIO(audio_data)
            
            # 加载并播放
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.set_volume(self.default_volume)  # 设置音量
            pygame.mixer.music.play()
            
            self.is_playing = True
            
            # 等待播放完成，同时检查是否需要打断
            while pygame.mixer.music.get_busy():
                # 检查是否需要打断
                if check_interrupt_callback and check_interrupt_callback():
                    print("🛑 播放被打断")
                    pygame.mixer.music.stop()
                    self.is_playing = False
                    return False
                
                pygame.time.Clock().tick(10)
            
            self.is_playing = False
            return True
            
        except Exception as e:
            print(f"❌ 播放错误: {e}")
            self.is_playing = False
            return False
    
    def stop(self):
        """停止播放"""
        pygame.mixer.music.stop()
        self.is_playing = False
    
    def is_busy(self):
        """
        检查是否正在播放
        
        Returns:
            bool: 是否正在播放
        """
        return self.is_playing
