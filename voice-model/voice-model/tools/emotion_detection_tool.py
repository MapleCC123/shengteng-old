"""
情感检测工具
用于语音助手集成
"""

import sys
import os
import cv2
import time

# 添加情感识别模块路径
emotion_app_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                 "real-time-face-emotion-analysis")
sys.path.insert(0, emotion_app_path)

from emotion_app.vision.camera.camera import Camera
from emotion_app.vision.face.pipeline import FacePipeline
from emotion_app.vision.emotion.vit_emotion_predictor import ViTEmotionPredictor
from emotion_app.vision.emotion.label_smoother import EmotionLabelSmoother
from emotion_app.vision.draw.overlay import draw_emotion


class EmotionDetector:
    """无 GUI 的情感检测器"""
    
    def __init__(self):
        """初始化情感检测器"""
        # 模型路径
        model_path = os.path.join(emotion_app_path, "facial_emotions_detection")
        
        print("🔄 初始化情感检测模块...")
        self.camera = None
        self.face_pipeline = FacePipeline(enable_eye_verify=True)
        self.emotion_predictor = ViTEmotionPredictor(model_path)
        self.emotion_smoother = EmotionLabelSmoother(window=5)
        print("✅ 情感检测模块初始化完成")
    
    def detect_emotion_once(self, duration=5, show_window=True):
        """
        检测一次情绪（持续指定时长）
        
        Args:
            duration: 检测时长（秒）
            show_window: 是否显示窗口
            
        Returns:
            dict: 检测结果 {"emotion": "happy", "emotion_cn": "开心", "confidence": 0.95}
        """
        camera_opened = False  # 标记摄像头是否是本次打开的
        try:
            # 打开摄像头
            if self.camera is None:
                self.camera = Camera(camera_index=0)
                camera_opened = True
            
            print(f"\n📷 开始情绪检测（{duration}秒）...")
            
            # 收集情绪结果
            emotion_results = []
            start_time = time.time()
            frame_count = 0
            
            while time.time() - start_time < duration:
                frame = self.camera.read()
                if frame is None:
                    continue
                
                frame_count += 1
                
                # 检测人脸
                faces = self.face_pipeline.process(frame)
                
                if len(faces) > 0:
                    # 只处理第一张人脸
                    x, y, w, h = faces[0]
                    
                    # 边界检查
                    if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
                        continue
                    
                    # 提取人脸
                    face_img = frame[y:y+h, x:x+w]
                    
                    try:
                        # 预测情绪
                        result = self.emotion_predictor.predict(face_img)
                        if result:
                            emotion_label = result["label"]
                            confidence = result["confidence"]
                            
                            # 平滑处理
                            smoothed_emotion = self.emotion_smoother.update(emotion_label)
                            emotion_cn = self.emotion_predictor.get_emotion_cn(smoothed_emotion)
                            
                            # 保存结果
                            emotion_results.append({
                                "emotion": smoothed_emotion,
                                "emotion_cn": emotion_cn,
                                "confidence": confidence
                            })
                            
                            # 绘制标签
                            label = f"{emotion_cn}:{confidence*100:.1f}%"
                            frame = draw_emotion(frame, x, y, w, h, label)
                            
                            # 显示当前情绪
                            if frame_count % 10 == 0:  # 每10帧显示一次
                                print(f"  检测到: {emotion_cn} ({confidence*100:.1f}%)")
                    
                    except Exception as e:
                        print(f"  ⚠️ 预测失败: {e}")
                
                # 显示窗口
                if show_window:
                    cv2.imshow("情绪检测", frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
            
            # 统计最常见的情绪
            if emotion_results:
                # 按情绪分组统计
                emotion_counts = {}
                for result in emotion_results:
                    emotion = result["emotion"]
                    if emotion not in emotion_counts:
                        emotion_counts[emotion] = []
                    emotion_counts[emotion].append(result["confidence"])
                
                # 找出最常见的情绪
                most_common_emotion = max(emotion_counts.keys(), 
                                         key=lambda e: len(emotion_counts[e]))
                avg_confidence = sum(emotion_counts[most_common_emotion]) / len(emotion_counts[most_common_emotion])
                emotion_cn = self.emotion_predictor.get_emotion_cn(most_common_emotion)
                
                result = {
                    "emotion": most_common_emotion,
                    "emotion_cn": emotion_cn,
                    "confidence": avg_confidence,
                    "total_frames": frame_count,
                    "detected_frames": len(emotion_results)
                }
                
                print(f"\n✅ 检测完成！")
                print(f"  主要情绪: {emotion_cn} ({most_common_emotion})")
                print(f"  平均置信度: {avg_confidence*100:.1f}%")
                print(f"  检测帧数: {len(emotion_results)}/{frame_count}")
                
                return result
            else:
                print("\n⚠️ 未检测到人脸或情绪")
                return None
        
        except Exception as e:
            print(f"\n❌ 检测失败: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        finally:
            # 关闭窗口
            if show_window:
                cv2.destroyAllWindows()
                # 等待窗口完全关闭
                cv2.waitKey(1)
                print("🪟 窗口已关闭")
            
            # 如果摄像头是本次打开的，则关闭它
            if camera_opened and self.camera:
                self.camera.release()
                self.camera = None
                print("📷 摄像头已释放")
    
    def cleanup(self):
        """清理资源"""
        try:
            if self.camera:
                self.camera.release()
                self.camera = None
                print("📷 摄像头已释放")
            cv2.destroyAllWindows()
            # 等待窗口完全关闭
            cv2.waitKey(1)
            print("🪟 所有窗口已关闭")
        except Exception as e:
            print(f"⚠️ 清理资源时出错: {e}")


# 全局检测器实例（延迟初始化）
_detector = None


def get_detector():
    """获取全局检测器实例"""
    global _detector
    if _detector is None:
        _detector = EmotionDetector()
    return _detector


def detect_user_emotion(duration=5, show_window=True) -> str:
    """
    检测用户情绪（供工具调用）
    
    Args:
        duration: 检测时长（秒），默认5秒 - 可以是 int、str 或包含参数的字符串
        show_window: 是否显示检测窗口，默认True
        
    Returns:
        str: 检测结果描述
    """
    try:
        # 处理参数格式：可能是 "10:true" 或 "5" 或直接是 int 或空字符串
        if duration is None or duration == "":
            duration = 5
        elif isinstance(duration, str):
            # 如果是 "10:true" 这样的格式
            if ':' in duration:
                parts = duration.split(':')
                try:
                    duration = int(float(parts[0]))
                except (ValueError, TypeError):
                    print(f"⚠️  无效的时长参数: {parts[0]}，使用默认值 5 秒")
                    duration = 5
                if len(parts) > 1:
                    show_window = parts[1].lower() in ['true', '1', 'yes']
            else:
                # 如果只是 "5" 这样的数字字符串
                try:
                    duration = int(float(duration))
                except (ValueError, TypeError):
                    print(f"⚠️  无效的时长参数: {duration}，使用默认值 5 秒")
                    duration = 5
        else:
            # 确保 duration 是整数
            try:
                duration = int(float(duration))
            except (ValueError, TypeError):
                print(f"⚠️  无效的时长参数: {duration}，使用默认值 5 秒")
                duration = 5
        
        # 限制时长范围
        if duration < 1:
            duration = 1
        elif duration > 60:
            duration = 60
        
        # 确保 show_window 是布尔值
        if isinstance(show_window, str):
            show_window = show_window.lower() in ['true', '1', 'yes']
        detector = get_detector()
        result = detector.detect_emotion_once(duration=duration, show_window=show_window)
        
        if result:
            emotion_cn = result["emotion_cn"]
            confidence = result["confidence"]
            detected_frames = result["detected_frames"]
            total_frames = result["total_frames"]
            
            # 根据置信度给出不同的描述
            if confidence > 0.8:
                confidence_desc = "非常确定"
            elif confidence > 0.6:
                confidence_desc = "比较确定"
            else:
                confidence_desc = "可能"
            
            # 根据检测帧数比例判断稳定性
            detection_rate = detected_frames / total_frames if total_frames > 0 else 0
            if detection_rate > 0.7:
                stability_desc = "情绪稳定"
            elif detection_rate > 0.4:
                stability_desc = "情绪有波动"
            else:
                stability_desc = "检测不太稳定"
            
            return f"我{confidence_desc}你现在的情绪是{emotion_cn}（置信度{confidence*100:.1f}%）。{stability_desc}，在{total_frames}帧中检测到{detected_frames}帧。"
        else:
            return "抱歉，我没有检测到你的人脸或情绪。请确保你在摄像头前，光线充足。"
    
    except Exception as e:
        return f"抱歉，情绪检测出现错误：{str(e)}"


if __name__ == "__main__":
    # 测试
    print("=" * 60)
    print("情绪检测工具测试")
    print("=" * 60)
    
    result = detect_user_emotion(duration=5, show_window=True)
    print(f"\n结果: {result}")
