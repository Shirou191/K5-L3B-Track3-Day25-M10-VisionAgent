"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    x1, x2 = sorted((x1, x2))
    y1, y2 = sorted((y1, y2))

    def _px(v, size):
        return int(round(max(0.0, min(1000.0, v)) * size / 1000.0))

    return [_px(x1, img_w), _px(y1, img_h), _px(x2, img_w), _px(y2, img_h)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as im:
        img = ImageOps.exif_transpose(im).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    width = max(3, round(min(w, h) / 200))
    font_size = max(14, round(min(w, h) / 30))
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", font_size)
    except OSError:
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()

    def _label(text, x1, y1, y2, color, above):
        """GOLD đặt trên box, PRED đặt dưới box để hai nhãn không đè nhau khi box gần trùng."""
        tb = draw.textbbox((0, 0), text, font=font)
        lw, lh = tb[2] - tb[0] + 2 * width, tb[3] - tb[1] + 2 * width
        ty = y1 - lh if above else y2
        if ty < 0 or ty + lh > h:  # tràn mép ảnh thì đặt vào trong box
            ty = y1 if above else y2 - lh
        draw.rectangle((x1, ty, x1 + lw, ty + lh), fill=color)
        draw.text((x1 + width - tb[0], ty + width - tb[1]), text, fill=(255, 255, 255), font=font)

    for box, color, name, above in ((gold_box, GOLD_COLOR, "GOLD", True), (pred_box, PRED_COLOR, "PRED", False)):
        if not box:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        draw.rectangle((x1, y1, x2, y2), outline=color, width=width)
        _label(name, x1, y1, y2, color, above)

    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        pad = max(4, width)
        draw.rectangle((0, 0, tb[2] - tb[0] + 2 * pad, tb[3] - tb[1] + 2 * pad), fill=(0, 0, 0))
        draw.text((pad - tb[0], pad - tb[1]), caption, fill=(255, 255, 255), font=font)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return out_path
