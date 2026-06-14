from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPixmap, QImage
import cv2


class CameraPanel(QLabel):
    """
    显示摄像头帧
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setScaledContents(True)

    def set_frame(self, frame):
        """
        将 OpenCV BGR 图像显示到 QLabel
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qimg = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        self.setPixmap(pixmap)
