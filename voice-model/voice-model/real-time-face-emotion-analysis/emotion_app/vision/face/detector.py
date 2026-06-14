import cv2
import os


class FaceDetector:
    """
    Haar 单人脸检测器
    - 允许更多候选进入
    - 通过评分而非硬过滤选最优
    """

    def __init__(self, enable_eye_verify=True):
        base = os.path.dirname(__file__)

        self.face_cascade = cv2.CascadeClassifier(
            os.path.join(base, "haarcascade_frontalface_default.xml")
        )

        eye_path = os.path.join(base, "haarcascade_eye.xml")
        self.eye_cascade = (
            cv2.CascadeClassifier(eye_path)
            if enable_eye_verify and os.path.exists(eye_path)
            else None
        )

    def detect(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        #   Haar 参数
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,     # 图像金字塔的缩放比例,值越小则越精准，速度更慢，更易误报；值越大反之。通常 1.01-1.3，推荐 1.05-1.2
            minNeighbors=2,      # 合并候选框的阈值，值小召回率高，值大准确率高
            minSize=(24, 24)     # 检测目标的最小尺寸
        )

        if len(faces) == 0:
            return None

        h, w = gray.shape
        best_face = None
        best_score = -1e9

        for (x, y, fw, fh) in faces:
            score = 0.0

            # ---------- 面积评分 ----------
            area_ratio = (fw * fh) / (w * h)
            score += area_ratio * 6.0   # 稍微提高权重

            # 面积过小只扣分，不直接淘汰
            if area_ratio < 0.003:
                score -= 2.0

            # ---------- 长宽比惩罚（放宽） ----------
            aspect = fw / fh if fh > 0 else 0
            score -= abs(aspect - 0.9) * 1.5   # 原来更严

            # ---------- 眼睛检测：加分 ----------
            if self.eye_cascade is not None:
                roi = gray[y:y + fh, x:x + fw]
                eyes = self.eye_cascade.detectMultiScale(
                    roi,
                    scaleFactor=1.1,
                    minNeighbors=1,
                    minSize=(fw // 10, fh // 10)
                )
                if len(eyes) >= 1:
                    score += 1.5   # 有眼睛加分
                else:
                    score -= 0.5   # 没有眼睛轻微扣分

            if score > best_score:
                best_score = score
                best_face = (x, y, fw, fh)

        return best_face
