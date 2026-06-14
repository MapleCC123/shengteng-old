"""
核心模块 - 可复用的基础功能
"""
from .models import FallClassifier
from .detector import BaseDetector
from .config import Config
from .utils import preprocess_image

__all__ = [
    'FallClassifier',
    'BaseDetector',
    'Config',
    'preprocess_image',
]

__version__ = '1.0.0'
