import sys
import os
import logging
from PyQt6.QtWidgets import QApplication
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from emotion_app.core.app_controller import AppController
from emotion_app.ui.main_window import MainWindow


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def main():
    app = QApplication(sys.argv)
    
    vit_model_dir = "facial_emotions_detection"
    if not os.path.exists(vit_model_dir):
        print(f"错误: ViT 模型目录不存在: {vit_model_dir}")
        print("请确保已下载 ViT 表情模型到该目录")
        sys.exit(1)
    
    print(f"使用 ViT 模型: {vit_model_dir}")
    controller = AppController(vit_model_dir)
    window = MainWindow(controller)
    window.show()
    sys.exit(app.exec())
    controller.stop()


if __name__ == "__main__":
    main()
