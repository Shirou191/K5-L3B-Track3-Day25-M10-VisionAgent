"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Điền 2 hằng số theo KẾT QUẢ convention_probe.json (đừng đoán!), rồi hoàn thiện to_standard_box.
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
INFERRED_SCALE = None  # TODO: "norm1000" | "relative01" | "absolute_pixels"
INFERRED_ORDER = None  # TODO: "xyxy" | "yxyx"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if (INFERRED_SCALE not in ("norm1000", "relative01", "absolute_pixels")
            or INFERRED_ORDER not in ("xyxy", "yxyx")):
        raise ValueError("Chưa điền INFERRED_SCALE / INFERRED_ORDER theo convention_probe.json")
    a, b, c, d = map(float, raw_box)
    x1, y1, x2, y2 = (a, b, c, d) if INFERRED_ORDER == "xyxy" else (b, a, d, c)
    if INFERRED_SCALE == "relative01":
        fx = fy = 1000.0
    elif INFERRED_SCALE == "absolute_pixels":
        fx, fy = 1000.0 / img_w, 1000.0 / img_h
    else:
        fx = fy = 1.0
    xs = sorted((x1 * fx, x2 * fx))
    ys = sorted((y1 * fy, y2 * fy))
    return [round(min(1000.0, max(0.0, v)), 1) for v in (xs[0], ys[0], xs[1], ys[1])]
