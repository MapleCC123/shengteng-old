"""
基础Agent类
"""


class BaseAgent:
    """
    所有Agent的基类
    """

    def __init__(self, name: str):
        self.name = name
