#!/usr/bin/env python3
"""og-image.png (1200x630) 생성 — 카카오톡·X 공유 미리보기용."""

import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

W, H = 1200, 630
BG = (255, 248, 245)
INK = (27, 25, 24)
MUTED = (118, 106, 101)
A_BG = (255, 239, 232)
A_ACC = (255, 87, 51)
B_BG = (238, 245, 255)
B_ACC = (37, 99, 235)
WHITE = (255, 255, 255)


def font(size):
    return ImageFont.truetype(FONT, size)


def bold_text(d, xy, text, size, fill, stroke=2):
    d.text(xy, text, font=font(size), fill=fill, stroke_width=stroke, stroke_fill=fill)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# 배경 장식 원
d.ellipse((960, -180, 1360, 220), fill=(255, 232, 222))
d.ellipse((1040, 430, 1360, 750), fill=(228, 238, 255))

# 상단 라벨
d.rounded_rectangle((84, 78, 336, 128), radius=25, fill=WHITE, outline=(240, 220, 212), width=2)
d.text((110, 91), "매일 새 문제", font=font(28), fill=MUTED)

# 제목
bold_text(d, (80, 160), "오늘의 밸런스", 104, INK, stroke=3)

# 부제
bold_text(d, (86, 300), "직장 · 연애 · 돈 · 일상 10문제", 50, A_ACC, stroke=1)
d.text((88, 376), "내 취향 말고, 한국인 다수파가 고를 쪽을 맞혀보세요", font=font(32), fill=MUTED)

# A / B 카드
card_y0, card_y1 = 452, 560
d.rounded_rectangle((84, card_y0, 560, card_y1), radius=26, fill=A_BG)
d.rounded_rectangle((640, card_y0, 1116, card_y1), radius=26, fill=B_BG)
d.text((116, card_y0 + 20), "OPTION A", font=font(24), fill=A_ACC)
bold_text(d, (116, card_y0 + 52), "칼퇴한다", 40, (122, 29, 8), stroke=1)
d.text((672, card_y0 + 20), "OPTION B", font=font(24), fill=B_ACC)
bold_text(d, (672, card_y0 + 52), "한 시간만 먹고 빠진다", 34, (18, 49, 122), stroke=1)

# VS 배지
d.ellipse((570, 478, 630, 538), fill=INK)
d.text((589, 491), "VS", font=font(24), fill=WHITE)

# 하단 URL
d.text((88, 585), "suface0-coder.github.io/Today-balance", font=font(24), fill=MUTED)

img.save(os.path.join(ROOT, "og-image.png"), "PNG", optimize=True)
print("og-image.png 저장 완료 (1200x630)")
