import cv2
from PIL import ImageFont, ImageDraw, Image
import numpy as np


FONT_PATH = "../../resource/fonts/simhei.ttf"


def draw_emotion(frame, x, y, w, h, emotion_text, color=(0, 255, 0)):
    """
    在 OpenCV 图像上绘制中文情绪和边框
    """
    img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    font = ImageFont.truetype(FONT_PATH, max(int(h/5), 16))

    draw.rectangle([x, y, x+w, y+h], outline=color, width=2)
    draw.text((x, y-20), emotion_text, font=font, fill=color)

    frame = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    return frame
