"""
工具执行Agent
"""

import re
from core.tools_manager import ToolsManager
from agents.base_agent import BaseAgent


class TaskAgent(BaseAgent):
    """
    工具执行Agent
    """

    def __init__(self):
        super().__init__("TaskAgent")
        self.tools = ToolsManager()

    def register_tool(self, name: str, description: str, function):
        """
        注册工具
        """
        self.tools.register_tool(name, description, function)

    def get_tools_description(self, allowed_tools: list = None) -> str:
        """
        获取工具描述，可指定只显示允许的工具
        
        Args:
            allowed_tools: 允许显示的工具列表
            
        Returns:
            str: 工具描述文本
        """
        return self.tools.get_tools_description(allowed_tools)

    def execute(self, text: str, allowed_tools: list = None) -> str:
        """
        执行 LLM 输出中的动作，但只允许白名单工具
        
        Args:
            text: AI 回复的文本
            allowed_tools: 允许执行的工具列表
            
        Returns:
            str: 处理后的文本
        """
        return self.tools.execute_actions(text, allowed_tools=allowed_tools)

    def list_tools(self):
        """
        列出所有已注册的工具
        """
        self.tools.list_tools()
