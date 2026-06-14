import logging
import sys
import cv2
import numpy as np
import os

from PyQt6.QtCore import QTimer
from emotion_app.vision.camera.camera import Camera
from emotion_app.vision.face.pipeline import FacePipeline
from emotion_app.vision.emotion.vit_emotion_predictor import ViTEmotionPredictor
from emotion_app.vision.emotion.label_smoother import EmotionLabelSmoother
from emotion_app.vision.draw.overlay import draw_emotion



logger = logging.getLogger(__name__)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

class AppController:
    """
    控制器：协调摄像头读取、人脸检测、情绪预测、UI更新
    """

    def __init__(self, model_path: str, weight_path: str = None):
        """
        Args:
            model_path: ViT 预训练模型目录路径
            weight_path: 微调权重路径（可选）
        """
        self.camera = Camera(camera_index=0)
        self.face_pipeline = FacePipeline(enable_eye_verify=True)
        
        self.emotion_predictor = ViTEmotionPredictor(model_path, weight_path)
        self.emotion_smoother = EmotionLabelSmoother(window=5)
        
        self.paused = False
        self.camera_panel = None
        self.status_bar = None
        self.control_panel = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)
        self.frame_count = 0
    
    def bind_ui(self, camera_panel, status_bar, control_panel):
        """
        绑定 UI 组件
        """
        self.camera_panel = camera_panel
        self.status_bar = status_bar
        self.control_panel = control_panel
        self.control_panel.switch_camera_signal.connect(self.on_switch_camera)
        self.control_panel.pause_signal.connect(self.on_pause)
        self.control_panel.resume_signal.connect(self.on_resume)
        self.control_panel.snapshot_signal.connect(self.on_snapshot)
    
    def on_switch_camera(self, index):
        self.camera.release()
        self.camera = Camera(camera_index=index)
        self.status_bar.show_message(f"切换摄像头: {index}")
        self.frame_count = 0
    
    def on_pause(self):
        self.paused = True
        self.status_bar.show_message("摄像头已暂停")
    
    def on_resume(self):
        self.paused = False
        self.status_bar.show_message("摄像头已继续")
    
    def on_snapshot(self, file_path):
        frame = self.camera_panel.pixmap().toImage()
        frame.save(file_path)
        self.status_bar.show_message(f"截图保存到: {file_path}")
    
    def update_frame(self):
        """
        每帧更新：读取摄像头 → 检测人脸 → 情绪预测 → 绘制 → 更新 UI
        """
        if self.paused:
            return
        
        frame = self.camera.read()
        if frame is None:
            return
        
        self.frame_count += 1
        faces = self.face_pipeline.process(frame)
        
        for (x, y, w, h) in faces:
            if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
                continue
            
            face_img = frame[y:y+h, x:x+w]
            try:
                result = self.emotion_predictor.predict(face_img)
                if result:
                    emotion_label = result["label"]
                    confidence = result["confidence"]
                    smoothed_emotion_label = self.emotion_smoother.update(emotion_label)
                    emotion_cn = self.emotion_predictor.get_emotion_cn(smoothed_emotion_label)
                    label = f"{emotion_cn}:{confidence*100:.1f}%"
                else:
                    label = "识别失败"
            except Exception as e:
                logger.error(f"情绪预测失败: {e}")
                label = "识别失败"
            
            frame = draw_emotion(frame, x, y, w, h, label)
        
        if self.camera_panel:
            self.camera_panel.set_frame(frame)
            self.status_bar.show_message(f"检测到 {len(faces)} 张人脸")
    
    def stop(self):
        """释放资源"""
        self.timer.stop()
        self.camera.release()
