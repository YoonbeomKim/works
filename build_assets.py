#!/usr/bin/env python3
"""잡부스웍스 공개 웹사이트 이미지 자산 생성 (OG 이미지 · 애플 터치 아이콘).

사용: python3 build_assets.py
결과: img/og-image.jpg (1200x630), apple-touch-icon.png (180x180)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
NAVY = (15, 23, 42)
ACCENT = (234, 88, 12)


def font(size):
    return ImageFont.truetype(FONT, size)


def tracked(draw, xy, text, f, fill, spacing=0, stroke=0):
    """자간을 준 글자를 그린다."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)
        x += draw.textlength(ch, font=f) + spacing
    return x


def cover(im, w, h, top_bias=0.42):
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    im = im.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    nw, nh = im.size
    left = (nw - w) // 2
    top = int((nh - h) * top_bias)
    return im.crop((left, top, left + w, top + h))


def build_og():
    w, h = 1200, 630
    photo = Image.open(ROOT / "img/slide-roof.jpg").convert("RGB")
    base = cover(photo, w, h).convert("RGBA")

    # 왼쪽에서 오른쪽으로 짙어지는 네이비 오버레이
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = overlay.load()
    for x in range(w):
        if x < 640:
            a = 246
        elif x < 980:
            a = int(246 * (1 - (x - 640) / 340) ** 1.2) + 30
        else:
            a = 30
        for y in range(h):
            # 아래쪽은 살짝 더 어둡게
            extra = int(38 * (y / h) ** 2)
            od[x, y] = (11, 18, 32, min(255, a + extra))
    base = Image.alpha_composite(base, overlay)

    d = ImageDraw.Draw(base)
    x = 84
    tracked(d, (x, 92), "JEJU · LEAK · BATH · WATERPROOF", font(21), (249, 115, 22), spacing=2.6)
    d.rectangle([x, 138, x + 54, 142], fill=ACCENT)

    d.text((x - 3, 176), "잡부스웍스", font=font(96), fill=(255, 255, 255),
           stroke_width=2, stroke_fill=(255, 255, 255))
    d.text((x, 300), "제주 누수복구 · 욕실 리모델링", font=font(38), fill=(226, 232, 240))
    d.text((x, 352), "옥상·외벽 방수 · 철거", font=font(38), fill=(226, 232, 240))

    # 전화 pill
    label = "상담·견적  0507-1454-8990"
    f = font(30)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([x, 434, x + tw + 56, 500], radius=33, fill=ACCENT)
    d.text((x + 28, 448), label, font=f, fill=(255, 255, 255))

    d.text((x, 540), "제주시 · 서귀포시 전 지역 시공  |  대표가 직접 진단합니다",
           font=font(21), fill=(148, 163, 184))

    base.convert("RGB").save(ROOT / "img/og-image.jpg", quality=90, optimize=True, progressive=True)
    print("img/og-image.jpg", (w, h))


def build_touch_icon():
    s = 180
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=40, fill=ACCENT + (255,))
    lw = 13
    c = (255, 255, 255, 255)
    d.line([(33, 84), (90, 38), (147, 84)], fill=c, width=lw, joint="curve")
    d.line([(48, 76), (48, 140)], fill=c, width=lw)
    d.line([(48, 140), (132, 140)], fill=c, width=lw)
    d.line([(132, 140), (132, 76)], fill=c, width=lw)
    d.line([(75, 140), (75, 105)], fill=c, width=lw)
    d.line([(75, 105), (105, 105)], fill=c, width=lw)
    d.line([(105, 105), (105, 140)], fill=c, width=lw)
    for xx, yy in [(33, 84), (147, 84), (48, 140), (132, 140), (48, 76), (132, 76)]:
        d.ellipse([xx - lw // 2, yy - lw // 2, xx + lw // 2, yy + lw // 2], fill=c)
    im.save(ROOT / "apple-touch-icon.png")
    print("apple-touch-icon.png", (s, s))


if __name__ == "__main__":
    build_og()
    build_touch_icon()
