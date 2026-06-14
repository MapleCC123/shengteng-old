"""
工具管理器
负责注册和执行各种工具（通话、音乐、天气等）
"""

import re
from typing import Callable, Dict, Any


class ToolsManager:
    """工具管理器"""
    
    def __init__(self):
        """初始化工具管理器"""
        self.tools: Dict[str, Dict[str, Any]] = {}
    
    def register_tool(self, name: str, description: str, function: Callable):
        """
        注册工具
        
        Args:
            name: 工具名称（如 "make_call"）
            description: 工具描述（告诉 AI 什么时候用）
            function: 实际执行的函数
        """
        self.tools[name] = {
            "description": description,
            "function": function
        }
        print(f"✅ 已注册工具: {name}")
    
    def get_tools_description(self, allowed_tools: list = None) -> str:
        """
        获取工具描述，可指定只显示允许的工具
        
        Args:
            allowed_tools: 允许显示的工具列表
            
        Returns:
            str: 工具描述文本
        """
        if not self.tools:
            return "暂无可用工具"
        
        descriptions = []
        for name, tool in self.tools.items():
            if allowed_tools and name not in allowed_tools:
                continue
            descriptions.append(f"- [ACTION:{name}:参数] - {tool['description']}")
        return "\n".join(descriptions)
    
    def execute_actions(self, text: str, allowed_tools: list = None) -> str:
        """
        执行 LLM 输出中的动作，但只允许白名单工具
        
        Args:
            text: AI 回复的文本
            allowed_tools: 允许执行的工具列表
            
        Returns:
            str: 处理后的文本（移除 ACTION 标记，用执行结果替换）
        """
        pattern = r'\[ACTION:(\w+):([^\]]+)\]'
        matches = re.findall(pattern, text)
        if not matches:
            return text

        result_text = re.sub(pattern, '', text).strip()
        action_results = []

        for tool_name, params in matches:
            if allowed_tools and tool_name not in allowed_tools:
                print(f"⚠️ 工具 {tool_name} 未被允许执行，已跳过")
                continue
            if tool_name in self.tools:
                try:
                    print(f"🔧 执行操作: {tool_name}({params})")
                    func = self.tools[tool_name]["function"]
                    result = func(params)
                    action_results.append(result)
                except Exception as e:
                    error_msg = f"❌ 执行失败: {str(e)}"
                    action_results.append(error_msg)
                    print(error_msg)
            else:
                print(f"⚠️ 未知工具: {tool_name}")

        if action_results:
            action_text = " ".join(action_results)
            return result_text + " " + action_text if result_text else action_text
        return result_text
    
    def list_tools(self):
        """
        列出所有已注册的工具
        """
        if not self.tools:
            print("暂无已注册的工具")
            return
        
        print("\n📦 已注册的工具：")
        for name, tool in self.tools.items():
            print(f"  - {name}: {tool['description']}")
            
    def parse_actions(self, text: str) -> list:
        """
        从LLM输出解析出可能的工具动作
        
        Args:
            text: LLM输出文本
            
        Returns:
            list: 解析出的动作列表，格式为 [{'name': tool_name, 'params': params}] 
        """
        pattern = r'\[ACTION:(\w+):([^\]]+)\]'
        matches = re.findall(pattern, text)
        
        actions = []
        for tool_name, params in matches:
            actions.append({
                'name': tool_name,
                'params': params
            })
        
        return actions
        
    def is_registered(self, tool_name: str) -> bool:
        """
        判断工具是否已注册
        
        Args:
            tool_name: 工具名称
            
        Returns:
            bool: 是否已注册
        """
        return tool_name in self.tools
        
    def execute_tool(self, tool_name: str, params: str = "") -> str:
        """
        真正调用工具函数
        
        Args:
            tool_name: 工具名称
            params: 工具参数
            
        Returns:
            str: 工具执行结果
        """
        if not self.is_registered(tool_name):
            return f"⚠️  未知工具: {tool_name}"
        
        tool_function = self.tools[tool_name]["function"]
        return tool_function(params)
