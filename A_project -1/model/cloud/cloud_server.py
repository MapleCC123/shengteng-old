from flask import Flask, request, jsonify
from transformers import ViTForImageClassification, ViTImageProcessor
import torch
from PIL import Image
import io
import base64

app = Flask(__name__)

# 模型路径
model_path = "real-time-face-emotion-analysis/facial_emotions_detection"

# 加载模型和处理器
print("Loading model...")
model = ViTForImageClassification.from_pretrained(model_path)
processor = ViTImageProcessor.from_pretrained(model_path)
print("Model loaded successfully!")

# 获取标签映射
id2label = model.config.id2label

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # 接收base64编码的图像
        data = request.json
        image_data = data['image']
        
        # 解码base64图像
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # 预处理图像
        inputs = processor(images=image, return_tensors="pt")
        
        # 进行预测
        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
            predicted_class_idx = logits.argmax(-1).item()
            predicted_label = id2label[predicted_class_idx]
            confidence = torch.nn.functional.softmax(logits, dim=-1)[0, predicted_class_idx].item()
        
        # 返回结果
        return jsonify({
            'emotion': predicted_label,
            'confidence': float(confidence)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # 在10.62.100.31上运行服务
    app.run(host='localhost', port=5000)
