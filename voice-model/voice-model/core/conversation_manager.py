"""
对话管理器
负责管理对话历史和上下文
"""

from typing import List, Dict
from config import SYSTEM_PROMPT


class ConversationManager:
    """对话管理器"""
    
    def __init__(self, system_prompt: str = None):
        """
        初始化对话管理器
        
        Args:
            system_prompt: 系统提示词（可选）
        """
        self.system_prompt = system_prompt or SYSTEM_PROMPT
        self.history: List[Dict[str, str]] = []
    
    def add_user_message(self, content: str):
        """
        添加用户消息
        
        Args:
            content: 消息内容
        """
        self.history.append({
            "role": "user",
            "content": content
        })
    
    def add_assistant_message(self, content: str):
        """
        添加助手消息
        
        Args:
            content: 消息内容
        """
        self.history.append({
            "role": "assistant",
            "content": content
        })
    
    def get_messages(self) -> List[Dict[str, str]]:
        """
        获取完整的消息列表（包含系统提示）
        
        Returns:
            List[Dict]: 消息列表
        """
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        messages.extend(self.history)
        return messages
    
    def clear_history(self):
        """清空对话历史"""
        self.history = []
    
    def get_history_count(self) -> int:
        """
        获取对话轮数
        
        Returns:
            int: 对话轮数
        """
        return len([m for m in self.history if m["role"] == "user"])
    
    def set_system_prompt(self, prompt: str):
        """
        设置系统提示词
        
        Args:
            prompt: 新的系统提示词
        """
        self.system_prompt = prompt
