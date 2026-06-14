from PyQt6.QtWidgets import QWidget, QPushButton, QHBoxLayout, QFileDialog
from PyQt6.QtCore import pyqtSignal


class ControlPanel(QWidget):
    """
    控制面板：
    - 切换摄像头
    - 暂停/继续
    - 截图
    """

    switch_camera_signal = pyqtSignal(int)
    pause_signal = pyqtSignal()
    resume_signal = pyqtSignal()
    snapshot_signal = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.paused = False
        self.current_camera_index = 0

        layout = QHBoxLayout()
        self.setLayout(layout)

        self.btn_switch = QPushButton("切换摄像头")
        self.btn_switch.clicked.connect(self.switch_camera)
        layout.addWidget(self.btn_switch)

        self.btn_pause = QPushButton("暂停")
        self.btn_pause.clicked.connect(self.toggle_pause)
        layout.addWidget(self.btn_pause)

        self.btn_snapshot = QPushButton("截图")
        self.btn_snapshot.clicked.connect(self.take_snapshot)
        layout.addWidget(self.btn_snapshot)

    def switch_camera(self):
        self.current_camera_index = 1 - self.current_camera_index
        self.switch_camera_signal.emit(self.current_camera_index)

    def toggle_pause(self):
        if self.paused:
            self.paused = False
            self.btn_pause.setText("暂停")
            self.resume_signal.emit()
        else:
            self.paused = True
            self.btn_pause.setText("继续")
            self.pause_signal.emit()

    def take_snapshot(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "保存截图", "", "PNG Files (*.png);;JPEG Files (*.jpg)")
        if file_path:
            self.snapshot_signal.emit(file_path)
