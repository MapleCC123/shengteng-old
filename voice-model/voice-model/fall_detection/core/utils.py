"""
工具函数模块 - 仅保留运行必要的函数
"""
import cv2
import torch
import numpy as np
from PIL import Image
from torchvision import transforms
from typing import Union


# 图像预处理pipeline
_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])


def preprocess_image(image: Union[np.ndarray, Image.Image]) -> torch.Tensor:
    """
    预处理图像
    
    Args:
        image: 输入图像（numpy array或PIL Image）
    
    Returns:
        tensor: 预处理后的张量
    """
    # 转换为PIL Image
    if isinstance(image, np.ndarray):
        # OpenCV BGR -> RGB
        if len(image.shape) == 3 and image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(image)
    
    # 应用预处理
    tensor = _transform(image)
    return tensor
