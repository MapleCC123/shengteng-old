"""
检测器基类和实现
"""
import torch
import numpy as np
from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

from .models import load_model
from .utils import preprocess_image


class BaseDetector(ABC):
    """检测器基类"""
    
    def __init__(self, threshold=0.65):
        self.threshold = threshold
    
    @abstractmethod
    def detect(self, image) -> Tuple[bool, float, Dict[str, Any]]:
        """
        检测摔倒
        
        Args:
            image: 输入图像（numpy array或PIL Image）
        
        Returns:
            is_fall: 是否检测到摔倒
            confidence: 置信度
            info: 额外信息
        """
        pass


class DeepLearningDetector(BaseDetector):
    """
    深度学习检测器
    
    Args:
        model_path: 模型文件路径
        threshold: 检测阈值
        device: 运行设备
    """
    
    def __init__(self, model_path, threshold=0.65, device=None):
        super().__init__(threshold)
        
        # 设备选择
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        # 加载模型
        self.model, self.checkpoint = load_model(model_path, self.device)
        
        print(f"✓ 模型加载成功")
        print(f"  设备: {self.device}")
        print(f"  训练时召回率: {self.checkpoint.get('recall', 0)*100:.1f}%")
        print(f"  阈值: {self.threshold*100:.0f}%")
    
    def detect(self, image) -> Tuple[bool, float, Dict[str, Any]]:
        """
        检测摔倒
        
        Args:
            image: 输入图像（numpy array或PIL Image）
        
        Returns:
            is_fall: 是否检测到摔倒
            confidence: 摔倒的置信度
            info: 额外信息字典
        """
        # 预处理
        input_tensor = preprocess_image(image).unsqueeze(0).to(self.device)
        
        # 推理
        with torch.no_grad():
            outputs = self.model(input_tensor)
            probs = torch.softmax(outputs, dim=1)
        
        # 获取摔倒概率
        fall_prob = probs[0][1].item()
        
        # 判断
        is_fall = fall_prob >= self.threshold
        
        # 额外信息
        info = {
            'fall_probability': fall_prob,
            'normal_probability': probs[0][0].item(),
            'threshold': self.threshold,
            'device': str(self.device)
        }
        
        return is_fall, fall_prob, info
    
    def batch_detect(self, images):
        """
        批量检测
        
        Args:
            images: 图像列表
        
        Returns:
            results: 检测结果列表
        """
        results = []
        for image in images:
            is_fall, confidence, info = self.detect(image)
            results.append({
                'is_fall': is_fall,
                'confidence': confidence,
                'info': info
            })
        return results


if __name__ == "__main__":
    # 测试检测器
    import cv2
    
    detector = DeepLearningDetector(
        model_path='../models/fall_classifier_deep.pth',
        threshold=0.65
    )
    
    # 测试图像
    image = cv2.imread('test.jpg')
    if image is not None:
        is_fall, confidence, info = detector.detect(image)
        print(f"\n检测结果:")
        print(f"  是否摔倒: {is_fall}")
        print(f"  置信度: {confidence*100:.1f}%")
        print(f"  详细信息: {info}")
