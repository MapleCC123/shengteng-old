from PyQt6.QtWidgets import QStatusBar


class StatusBar(QStatusBar):
    """显示状态信息"""

    def __init__(self, parent=None):
        super().__init__(parent)

    def show_message(self, msg, timeout=3000):
        super().showMessage(msg, timeout)
