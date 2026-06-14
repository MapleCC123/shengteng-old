"""
语音合成模块（TTS）
支持多种 TTS 引擎
"""

import io
import asyncio
import edge_tts


class TTSClient:
    """语音合成客户端"""
    
    def __init__(self, provider="edge", voice="zh-CN-XiaoxiaoNeural"):
        """
        初始化 TTS 客户端
        
        Args:
            provider: 提供商 ("edge", "cosyvoice")
            voice: 语音名称
        """
        self.provider = provider
        self.voice = voice
        self._cache = {}  # 音频缓存
        
        # 预合成常用短语
        self._preload_common_phrases()
    
    def _preload_common_phrases(self):
        """预合成常用短语，加快响应速度"""
        common_phrases = ["我在", "好的", "收到", "明白了"]
        
        print("🔄 预合成常用短语...")
        for phrase in common_phrases:
            try:
                audio = self.synthesize(phrase)
                self._cache[phrase] = audio
            except:
                pass  # 忽略预加载失败
        print("✅ 常用短语已缓存")
    
    def synthesize(self, text, max_retries=3):
        """
        合成语音（同步接口，带重试机制）
        
        Args:
            text: 要合成的文字
            max_retries: 最大重试次数
            
        Returns:
            bytes: 音频数据（MP3 格式）
        """
        # 检查文本是否为空
        if not text or not text.strip():
            print("⚠️  合成文本为空，返回默认音频")
            # 返回缓存中的默认音频或空字节
            return self._cache.get("我在", b"")
            
        # 检查缓存
        if text in self._cache:
            return self._cache[text]
        
        # 实时合成（带重试）
        if self.provider == "edge":
            for attempt in range(max_retries):
                try:
                    audio_data = asyncio.run(self._synthesize_edge(text))
                    if not audio_data or len(audio_data) < 12:
                        if attempt < max_retries - 1:
                            print(f"⚠️  合成音频无效，重试 {attempt + 1}/{max_retries}")
                            import time
                            time.sleep(0.5)  # 短暂延迟后重试
                            continue
                        else:
                            print("⚠️  合成音频无效，返回默认音频")
                            return self._cache.get("我在", b"")
                    return audio_data
                except Exception as e:
                    if attempt < max_retries - 1:
                        print(f"⚠️  TTS合成失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                        import time
                        time.sleep(1)  # 延迟后重试
                    else:
                        print(f"❌ TTS合成失败（已重试{max_retries}次）: {e}")
                        return self._cache.get("我在", b"")
            
            return self._cache.get("我在", b"")
        else:
            raise ValueError(f"不支持的提供商: {self.provider}")
    
    async def _synthesize_edge(self, text):
        """使用 Edge-TTS 合成"""
        audio_buffer = io.BytesIO()
        
        communicate = edge_tts.Communicate(text, self.voice)
        
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        
        audio_buffer.seek(0)
        return audio_buffer.read()
    
    async def synthesize_stream(self, text):
        """
        流式合成（边合成边返回）
        
        Args:
            text: 要合成的文字
            
        Yields:
            bytes: 音频数据块
        """
        if self.provider == "edge":
            communicate = edge_tts.Communicate(text, self.voice)
            
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    yield chunk["data"]
