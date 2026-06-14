from .detector import FaceDetector
from .tracker import FaceTracker


def _iou(bbox1, bbox2):
    """计算两个边界框的 IoU"""
    x1, y1, w1, h1 = bbox1
    x2, y2, w2, h2 = bbox2
    
    xi1 = max(x1, x2)
    yi1 = max(y1, y2)
    xi2 = min(x1 + w1, x2 + w2)
    yi2 = min(y1 + h1, y2 + h2)
    
    inter_w = max(0, xi2 - xi1)
    inter_h = max(0, yi2 - yi1)
    inter_area = inter_w * inter_h
    
    area1 = w1 * h1
    area2 = w2 * h2
    union_area = area1 + area2 - inter_area
    
    if union_area == 0:
        return 0
    
    return inter_area / union_area


class FacePipeline:
    """
    单人脸稳定管线
    """

    def __init__(self, enable_eye_verify=True, detect_interval=3):
        self.detector = FaceDetector(enable_eye_verify=enable_eye_verify)
        self.tracker = FaceTracker()
        self.frame_idx = 0
        self.detect_interval = detect_interval
        
        # 冷启动确认机制
        self.pending_face = None
        self.pending_count = 0
        self.confirm_threshold = 3  # 连续检测 3 次才确认

    def process(self, frame):
        # 如果 tracker 已激活 → 优先跟踪
        bbox = self.tracker.update(frame)
        if bbox is not None:
            #  修复方案三：每 N 帧对 tracker 做一次"人脸再验证"
            if self.frame_idx % 10 == 0:
                verify_face = self.detector.detect(frame)
                if verify_face is None or _iou(verify_face, bbox) < 0.3:
                    self.tracker.reset()
                    bbox = None
                else:
                    return [bbox]
            else:
                return [bbox]

        # tracker 不存在，才允许检测
        if self.frame_idx % self.detect_interval == 0:
            face = self.detector.detect(frame)
            if face is not None:
                # 修复方案二：冷启动确认机制
                if self.pending_face is None:
                    self.pending_face = face
                    self.pending_count = 1
                else:
                    # IoU 验证连续一致性
                    if _iou(face, self.pending_face) > 0.5:
                        self.pending_count += 1
                    else:
                        self.pending_face = face
                        self.pending_count = 1

                # 必须连续 3 次稳定检测，才允许 tracker 出生
                if self.pending_count >= self.confirm_threshold:
                    self.tracker.init(frame, self.pending_face)
                    self.pending_face = None
                    self.pending_count = 0
                    return [self.tracker.bbox]

        self.frame_idx += 1
        return []
