"""
全局播放状态管理器
用于跟踪当前正在播放的内容类型
"""


class PlaybackState:
    """播放状态管理器（单例）"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._current_type = None  # 当前播放类型：'news', 'audiobook', 'music', None
        self._current_content = None  # 当前播放内容的描述
        self._initialized = True
    
    def set_playing(self, content_type: str, content_desc: str = ""):
        """
        设置当前播放状态
        
        Args:
            content_type: 播放类型（'news', 'audiobook', 'music'）
            content_desc: 内容描述（可选）
        """
        self._current_type = content_type
        self._current_content = content_desc
        print(f"📻 播放状态: {content_type} - {content_desc}")
    
    def clear(self):
        """清除播放状态"""
        self._current_type = None
        self._current_content = None
        print("📻 播放状态已清除")
    
    def get_type(self) -> str:
        """
        获取当前播放类型
        
        Returns:
            str: 播放类型（'news', 'audiobook', 'music', None）
        """
        return self._current_type
    
    def get_content(self) -> str:
        """
        获取当前播放内容描述
        
        Returns:
            str: 内容描述
        """
        return self._current_content
    
    def is_playing(self) -> bool:
        """
        检查是否有内容正在播放
        
        Returns:
            bool: 是否正在播放
        """
        return self._current_type is not None
    
    def is_news(self) -> bool:
        """检查是否正在播放新闻"""
        return self._current_type == 'news'
    
    def is_audiobook(self) -> bool:
        """检查是否正在听书"""
        return self._current_type == 'audiobook'
    
    def is_music(self) -> bool:
        """检查是否正在播放音乐"""
        return self._current_type == 'music'


# 全局单例实例
playback_state = PlaybackState()
