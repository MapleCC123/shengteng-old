"""
语音机器人
只负责录音、播放和TTS
"""

from voice import StreamRecorder, ASRClient, TTSClient, AudioPlayer
import config


class VoiceBot:
    """只做 I/O 的语音机器人"""
    
    def __init__(self, orchestrator, api_key=None, asr_provider="local_whisper"):
        self.orchestrator = orchestrator
        self.recorder = StreamRecorder()
        self.asr = ASRClient(provider=asr_provider, api_key=api_key)
        self.tts = TTSClient(provider="edge")
        self.player = AudioPlayer()
        
        # 设置播放音量（从配置文件读取）
        if hasattr(config, 'TTS_VOLUME'):
            self.player.set_volume(config.TTS_VOLUME)
            print(f"🔊 TTS 播放音量设置为: {int(config.TTS_VOLUME * 100)}%")

    def record_once(self, duration=5):
        """
        录制固定时长的音频
        """
        return self.recorder.record_fixed_duration(duration)

    def record_until_silence(self, max_duration=5, silence_duration=1.0, min_speech_duration=0.5):
        """
        录音直到静音
        
        Args:
            max_duration: 最大录音时长（秒）
            silence_duration: 静音持续时长（秒）
            min_speech_duration: 最小说话时长（秒）
        """
        return self.recorder.record_until_silence(
            max_duration=max_duration, 
            silence_duration=silence_duration,
            min_speech_duration=min_speech_duration
        )

    def tts_synthesize(self, text):
        """
        语音合成
        """
        return self.tts.synthesize(text)

    def play_audio(self, audio_data):
        """
        播放音频
        """
        self.player.play(audio_data)

    def recognize_speech(self, audio_data):
        """
        语音识别
        """
        return self.asr.recognize(audio_data)

    def cleanup(self):
        """
        清理资源
        """
        self.recorder.stop_stream()

    def play_audio_interruptible(self, audio_data, check_interrupt_callback=None):
        """
        播放音频（可打断）
        
        Args:
            audio_data: 音频数据
            check_interrupt_callback: 检查是否需要打断的回调函数
            
        Returns:
            bool: True 表示播放完成，False 表示被打断
        """
        return self.player.play_interruptible(audio_data, check_interrupt_callback)
