from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout
from .camera_panel import CameraPanel
from .status_bar import StatusBar
from .control_panel import ControlPanel


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        self.setWindowTitle("Real-Time Emotion Analysis")
        self.resize(900, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        self.camera_panel = CameraPanel()
        layout.addWidget(self.camera_panel)

        self.control_panel = ControlPanel()
        layout.addWidget(self.control_panel)

        self.status_bar = StatusBar()
        self.setStatusBar(self.status_bar)

        self.controller.bind_ui(
            camera_panel=self.camera_panel,
            status_bar=self.status_bar,
            control_panel=self.control_panel
        )
