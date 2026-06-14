import cv2


class FaceTracker:
    """
    单目标 CSRT 跟踪器
    """

    def __init__(self, max_lost=20):
        self.tracker = None
        self.bbox = None
        self.lost = 0
        self.max_lost = max_lost

    def init(self, frame, bbox):
        self.tracker = cv2.TrackerCSRT_create()
        self.tracker.init(frame, bbox)
        self.bbox = bbox
        self.lost = 0

    def update(self, frame):
        if self.tracker is None:
            return None

        ok, bbox = self.tracker.update(frame)
        if ok:
            self.bbox = bbox
            self.lost = 0
            return bbox
        else:
            self.lost += 1
            if self.lost > self.max_lost:
                self.reset()
            return None

    def reset(self):
        self.tracker = None
        self.bbox = None
        self.lost = 0

    def is_active(self):
        return self.tracker is not None
