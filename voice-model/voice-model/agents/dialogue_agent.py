"""
语言对话Agent
- 负责对话与LLM
- 不直接执行工具
"""

from core.llm_client import LLMClient
from core.conversation_manager import ConversationManager
from config import SYSTEM_PROMPT
from agents.base_agent import BaseAgent


class DialogueAgent(BaseAgent):
    """
    语言对话Agent
    """

    def __init__(self, api_key: str = None, model_name: str = None):
        super().__init__("DialogueAgent")

        self.llm_client = LLMClient(api_key, model_name)
        self.conversation = ConversationManager(SYSTEM_PROMPT)

    # === 对外接口 ===

    def update_tools_prompt(self, tools_description: str, allowed_tools: list = None):
        """
        注入工具描述（由TaskAgent调用）
        
        Args:
            tools_description: 工具描述文本
            allowed_tools: 允许使用的工具列表（可用于过滤工具描述）
        """
        updated_prompt = SYSTEM_PROMPT.format(
            tools_description=tools_description
        )
        self.conversation.set_system_prompt(updated_prompt)

    def chat(self, user_input: str) -> str:
        """
        纯对话，不执行工具
        """
        self.conversation.add_user_message(user_input)
        messages = self.conversation.get_messages()

        ai_response = self.llm_client.chat(messages)

        self.conversation.add_assistant_message(ai_response)
        return ai_response
        
    def llm_inference(self, prompt: str) -> str:
        """
        无状态LLM调用，不影响对话历史
        用于事件类型判断、工具调用等
        """
        # 仅使用当前prompt进行LLM调用，不包含对话历史
        messages = [{"role": "user", "content": prompt}]
        return self.llm_client.chat(messages)

    # === 工具函数 ===

    def reset(self):
        self.conversation.clear_history()

    def test_connection(self) -> bool:
        return self.llm_client.test_connection()

    def get_conversation_count(self) -> int:
        """
        获取对话轮数
        """
        return self.conversation.get_history_count()

    def set_system_prompt(self, prompt: str):
        """
        设置系统提示词
        """
        self.conversation.set_system_prompt(prompt)
