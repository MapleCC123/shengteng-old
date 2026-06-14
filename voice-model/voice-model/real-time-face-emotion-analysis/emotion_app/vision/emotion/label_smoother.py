from collections import deque, Counter


class EmotionLabelSmoother:
    """情绪标签平滑器（时间稳定化，支持字符串标签）"""

    def __init__(self, window=5):
        """
        Args:
            window: 窗口大小（帧数）
        """
        self.window = window
        self.history = deque(maxlen=window)

    def update(self, emotion_label: str):
        """
        更新情绪历史
        Args:
            emotion_label: 当前情绪标签（字符串，如 "happy", "sad"）
        Returns:
            smoothed_emotion: 平滑后的情绪标签
        """
        self.history.append(emotion_label)

        if len(self.history) < self.window:
            return emotion_label

        emotion_counts = Counter(self.history)

        return emotion_counts.most_common(1)[0][0]
