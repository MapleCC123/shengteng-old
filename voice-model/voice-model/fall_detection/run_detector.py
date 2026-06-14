import cv2
from core.detector import DeepLearningDetector
from core.config import Config

def main():
    # 1. 加载配置与初始化检测器
    config = Config('configs/default.yaml')
    detector = DeepLearningDetector(
        model_path=config.get('model.path'),
        threshold=config.get('model.threshold')
    )
    
    # 2. 打开摄像头 (0 通常是内置摄像头)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ 错误：无法打开摄像头")
        return

    print("▶️ 开始实时检测... 按下 'q' 键退出")

    while True:
        # 读取当前帧
        ret, frame = cap.read()
        if not ret:
            break

        # 3. 调用你的检测器进行推理
        # 假设返回：是否摔倒(bool), 置信度(float), 其他信息(dict)
        is_fall, confidence, info = detector.detect(frame)

        # 4. 将结果可视化到画面上
        color = (0, 0, 255) if is_fall else (0, 255, 0)
        label = f"Fall: {is_fall} ({confidence:.2f})"
        
        cv2.putText(frame, label, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                    1, color, 2, cv2.LINE_AA)
        
        # 显示画面
        cv2.imshow('Fall Detection Real-time', frame)

        # 按 'q' 退出循环
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # 5. 释放资源
    cap.release()
    cv2.destroyAllWindows()
    print("👋 检测结束")

if __name__ == "__main__":
    main()