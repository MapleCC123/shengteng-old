"""
大语言模型客户端
负责与 LLM API 通信
"""

import requests
from typing import List, Dict
from config import API_KEY, API_URL, MODEL_NAME, TEMPERATURE, MAX_TOKENS


class LLMClient:
    """大语言模型客户端"""
    
    def __init__(self, api_key: str = None, model_name: str = None):
        """
        初始化客户端
        
        Args:
            api_key: API 密钥（可选，默认从 config 读取）
            model_name: 模型名称（可选，默认从 config 读取）
        """
        self.api_key = api_key or API_KEY
        self.model_name = model_name or MODEL_NAME
        self.api_url = API_URL
        
        if not self.api_key:
            raise ValueError("API Key 未设置！请在 config.py 中配置或传入参数")
    
    def chat(self, messages: List[Dict[str, str]], temperature: float = None) -> str:
        """
        发送消息并获取回复
        
        Args:
            messages: 消息列表，格式：[{"role": "user", "content": "..."}]
            temperature: 温度参数（可选）
            
        Returns:
            str: AI 回复内容
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature or TEMPERATURE,
            "max_tokens": MAX_TOKENS
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                error_msg = f"API 错误 {response.status_code}: {response.text}"
                print(f"❌ {error_msg}")
                return f"抱歉，出现了错误：{error_msg}"
                
        except requests.exceptions.Timeout:
            return "抱歉，请求超时了，请稍后再试。"
        except Exception as e:
            error_msg = f"连接错误: {str(e)}"
            print(f"❌ {error_msg}")
            return f"抱歉，出现了错误：{error_msg}"
    
    def test_connection(self) -> bool:
        """
        测试 API 连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            response = self.chat([{"role": "user", "content": "你好"}])
            return not response.startswith("抱歉")
        except:
            return False
