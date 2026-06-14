"""
风险判断Agent
"""

from agents.base_agent import BaseAgent


class SafetyAgent(BaseAgent):
    """
    风险判断Agent
    """

    def __init__(self):
        super().__init__("SafetyAgent")
