"""
模型定义模块
"""
import torch
import torch.nn as nn
from torchvision import models


class FallClassifier(nn.Module):
    """
    基于MobileNetV3的摔倒分类器
    
    Args:
        num_classes: 分类数量，默认2（正常/摔倒）
        pretrained: 是否使用预训练权重
    """
    
    def __init__(self, num_classes=2, pretrained=True):
        super().__init__()
        
        # 加载预训练的MobileNetV3
        weights = 'IMAGENET1K_V1' if pretrained else None
        self.backbone = models.mobilenet_v3_small(weights=weights)
        
        # 替换分类头
        in_features = self.backbone.classifier[-1].in_features
        self.backbone.classifier[-1] = nn.Linear(in_features, num_classes)
    
    def forward(self, x):
        """前向传播"""
        return self.backbone(x)
    
    def get_feature_extractor(self):
        """获取特征提取器（不包含分类头）"""
        return nn.Sequential(*list(self.backbone.children())[:-1])


def load_model(model_path, device='cpu', num_classes=2):
    """
    加载训练好的模型
    
    Args:
        model_path: 模型文件路径
        device: 运行设备 ('cpu' 或 'cuda')
        num_classes: 分类数量
    
    Returns:
        model: 加载好的模型
        checkpoint: 检查点信息（包含训练指标）
    """
    model = FallClassifier(num_classes=num_classes, pretrained=False)
    
    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(device)
    model.eval()
    
    return model, checkpoint


def save_model(model, save_path, **kwargs):
    """
    保存模型
    
    Args:
        model: 要保存的模型
        save_path: 保存路径
        **kwargs: 额外信息（如accuracy, recall等）
    """
    checkpoint = {
        'model_state_dict': model.state_dict(),
        **kwargs
    }
    torch.save(checkpoint, save_path)
    print(f"模型已保存: {save_path}")


if __name__ == "__main__":
    # 测试模型
    model = FallClassifier(num_classes=2, pretrained=False)
    x = torch.randn(1, 3, 224, 224)
    output = model(x)
    print(f"输入形状: {x.shape}")
    print(f"输出形状: {output.shape}")
    print(f"模型参数量: {sum(p.numel() for p in model.parameters()) / 1e6:.2f}M")
