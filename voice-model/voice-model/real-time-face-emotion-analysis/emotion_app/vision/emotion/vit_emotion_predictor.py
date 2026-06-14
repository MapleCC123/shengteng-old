import torch
import numpy as np
from PIL import Image
from transformers import ViTForImageClassification, ViTImageProcessor
import os


class ViTEmotionPredictor:
    """
    基于 Transformers 的 ViT 表情识别预测器
    - 支持加载预训练模型或微调权重
    - 不依赖 ModelScope / datasets
    """

    def __init__(self, model_dir: str, weight_path: str = None, device: str = None):
        self.model_dir = model_dir
        
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = device
        
        if not os.path.exists(model_dir):
            raise FileNotFoundError(f"模型目录不存在: {model_dir}")
        
        self.processor = ViTImageProcessor.from_pretrained(
            model_dir,
            local_files_only=True
        )
        
        self.model = ViTForImageClassification.from_pretrained(
            model_dir,
            local_files_only=True
        )
        
        if weight_path is not None:
            if not os.path.exists(weight_path):
                raise FileNotFoundError(f"模型权重不存在: {weight_path}")
            
            state_dict = torch.load(weight_path, map_location=self.device)
            
            missing, unexpected = self.model.load_state_dict(state_dict, strict=False)
            
            if missing or unexpected:
                print("⚠️  ViT 权重加载存在不匹配：")
                if missing:
                    print("  Missing keys:", missing)
                if unexpected:
                    print("  Unexpected keys:", unexpected)
            
            print(f"✅ 已加载微调权重: {weight_path}")

        
        self.model.to(self.device)
        self.model.eval()
        
        self.id2label = self.model.config.id2label
    
    @torch.no_grad()
    def predict(self, face_bgr: np.ndarray):
        """
        输入：
            face_bgr: OpenCV 裁剪的人脸 ROI（BGR, uint8）
        输出：
            {
              "label": "happy",
              "confidence": 0.91,
              "probs": {...}
            }
        """
        if face_bgr is None or face_bgr.size == 0:
            return None
        
        face_rgb = face_bgr[:, :, ::-1]
        image = Image.fromarray(face_rgb)
        
        inputs = self.processor(
            images=image,
            return_tensors="pt"
        )
        
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        outputs = self.model(**inputs)
        logits = outputs.logits
        
        probs = torch.softmax(logits, dim=-1)[0]
        conf, pred_id = torch.max(probs, dim=0)
        
        label = self.id2label[int(pred_id)]
        
        return {
            "label": label,
            "confidence": float(conf),
            "probs": {
                self.id2label[i]: float(probs[i])
                for i in range(len(probs))
            }
        }
    
    def get_emotion_cn(self, emotion_label: str):
        """
        根据英文标签获取中文情绪标签
        Args:
            emotion_label: str (e.g., "happy", "sad")
        Returns:
            emotion_cn: str
        """
        emotion_map = {
            'angry': '生气',
            'disgust': '厌恶',
            'fear': '恐惧',
            'happy': '开心',
            'sad': '难过',
            'surprise': '惊讶',
            'neutral': '中性'
        }
        return emotion_map.get(emotion_label, emotion_label)
