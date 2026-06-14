"""
摔倒检测工具
"""
import cv2
import sys
import os

# 添加 fall_detection 到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fall_detection.core.detector import DeepLearningDetector
from fall_detection.core.config import Config


# 全局检测器（避免重复加载）
_detector = None


def get_detector():
    """获取检测器实例（单例模式）"""
    global _detector
    if _detector is None:
        print("🔄 初始化摔倒检测器...")
        config = Config('fall_detection/configs/default.yaml')
        _detector = DeepLearningDetector(
            model_path=config.get('model.path'),
            threshold=config.get('model.threshold')
        )
        print("✅ 检测器初始化完成")
    return _detector


def check_fall_detection(duration=10):
    """
    打开摄像头检测摔倒
    
    Args:
        duration: 检测时长（秒），默认10秒。可以是字符串或数字
    
    Returns:
        str: 检测结果描述
    """
    cap = None  # 初始化为 None，确保在 finally 中可以访问
    try:
        # 确保 duration 是整数，处理各种输入情况
        if duration is None or duration == "":
            duration = 10
        else:
            try:
                duration = int(float(duration))  # 先转 float 再转 int，支持 "10.5" 这样的输入
            except (ValueError, TypeError):
                print(f"⚠️  无效的时长参数: {duration}，使用默认值 10 秒")
                duration = 10
        
        # 限制时长范围
        if duration < 1:
            duration = 1
        elif duration > 60:
            duration = 60
        
        # 获取检测器
        detector = get_detector()
        
        # 打开摄像头
        print("📷 打开摄像头...")
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return "抱歉，无法打开摄像头"
        
        print(f"✅ 摄像头已打开，将检测 {duration} 秒")
        print("💡 按 'q' 可提前退出")
        print("📺 正在打开检测窗口...")
        print("⚠️  请查看任务栏，窗口可能在后台！")
        
        # 创建窗口并置顶
        window_name = 'Fall Detection'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)  # 窗口置顶
        
        frame_count = 0
        max_frames = duration * 30  # 假设30fps
        fall_detected = False
        max_confidence = 0
        
        print("🎬 开始检测...")
        print("=" * 60)
        
        while frame_count < max_frames:
            ret, frame = cap.read()
            if not ret:
                print("⚠️  无法读取摄像头画面")
                break
            
            frame_count += 1
            
            # 每5帧检测一次
            if frame_count % 5 == 0:
                is_fall, confidence, info = detector.detect(frame)
                
                # 记录最高置信度
                if is_fall and confidence > max_confidence:
                    fall_detected = True
                    max_confidence = confidence
                    print(f"⚠️  检测到摔倒！置信度: {confidence*100:.1f}%")
                
                # 在画面上显示结果
                if is_fall:
                    color = (0, 0, 255)  # 红色
                    text = f"FALL DETECTED! {confidence*100:.1f}%"
                else:
                    color = (0, 255, 0)  # 绿色
                    text = f"Normal {(1-confidence)*100:.1f}%"
                
                cv2.rectangle(frame, (10, 10), (350, 60), color, -1)
                cv2.putText(frame, text, (20, 45), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                
                # 显示倒计时
                remaining = duration - (frame_count / 30)
                cv2.putText(frame, f"Time: {remaining:.1f}s", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # 显示画面
            cv2.imshow('Fall Detection', frame)
            
            # 必须调用 waitKey 才能显示窗口
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("⚠️  用户提前退出")
                break
        
        # 返回结果
        if fall_detected:
            return f"检测到摔倒！最高置信度 {max_confidence*100:.1f}%，请注意安全！"
        else:
            return f"未检测到摔倒，一切正常。"
    
    except Exception as e:
        print(f"❌ 检测错误: {e}")
        import traceback
        traceback.print_exc()
        return f"检测过程出错: {str(e)}"
    
    finally:
        # 确保摄像头和窗口被关闭
        if cap is not None:
            cap.release()
            print("📷 摄像头已释放")
        cv2.destroyAllWindows()
        # 等待窗口完全关闭
        cv2.waitKey(1)
        print("🪟 窗口已关闭")


def start_continuous_monitoring():
    """
    持续监控模式（不限时）
    
    Returns:
        str: 结果描述
    """
    cap = None  # 初始化为 None，确保在 finally 中可以访问
    try:
        detector = get_detector()
        
        print("📷 打开摄像头...")
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return "抱歉，无法打开摄像头"
        
        print("✅ 摄像头已打开，持续监控中...")
        print("💡 按 'q' 退出监控")
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # 每5帧检测一次
            if frame_count % 5 == 0:
                is_fall, confidence, info = detector.detect(frame)
                
                # 在画面上显示结果
                if is_fall:
                    color = (0, 0, 255)  # 红色
                    text = f"FALL DETECTED! {confidence*100:.1f}%"
                    print(f"⚠️  检测到摔倒！置信度: {confidence*100:.1f}%")
                else:
                    color = (0, 255, 0)  # 绿色
                    text = f"Normal {(1-confidence)*100:.1f}%"
                
                cv2.rectangle(frame, (10, 10), (350, 60), color, -1)
                cv2.putText(frame, text, (20, 45), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # 显示画面
            cv2.imshow('Fall Detection - Monitoring', frame)
            
            # 按 'q' 退出
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        return "监控已结束"
    
    except Exception as e:
        print(f"❌ 监控错误: {e}")
        import traceback
        traceback.print_exc()
        return f"监控过程出错: {str(e)}"
    
    finally:
        # 确保摄像头和窗口被关闭
        if cap is not None:
            cap.release()
            print("📷 摄像头已释放")
        cv2.destroyAllWindows()
        # 等待窗口完全关闭
        cv2.waitKey(1)
        print("🪟 窗口已关闭")


if __name__ == "__main__":
    # 测试
    result = check_fall_detection(duration=5)
    print(f"\n结果: {result}")
