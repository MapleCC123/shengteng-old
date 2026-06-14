"""
语音模块
"""

from .recorder import StreamRecorder
from .asr import ASRClient
from .tts import TTSClient
from .player import AudioPlayer

__all__ = ['StreamRecorder', 'ASRClient', 'TTSClient', 'AudioPlayer']
