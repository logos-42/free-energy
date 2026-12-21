#!/usr/bin/env python3
"""Phase Transducer 控制 PCB v2 高质量布局渲染（PIL，服务器执行）。

输出：Phase Transducer-CTRL-LAYOUT.png（2400×1700，2x 超采样）
内容：板体、真实 A* 走线（top/bottom 分层配色）、焊盘、过孔、丝印、尺寸标注。
"""

from __future__ import annotations
import json
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import board_v2 as B  # noqa: E402

FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not pathlib.Path(FONT_PATH).exists():
    FONT_PATH = "/System/Library/Fonts/PingFang.ttc"


def font(sz):
    try:
        return ImageFont.truetype(FONT_PATH, sz)
    except Exception:
        return ImageFont.load_default()


def main():
    route = json.loads((ROOT / "route.json").read_text(encoding="utf-8"))
    SS = 2
    W, H = 2400, 1700
    img = Image.new("RGB", (W * SS, H * SS), (246, 248, 251))
    d = ImageDraw.Draw(img)
    S = lambda v: int(v * SS)

    f_title = font(34 * SS)
    f_sub = font(17 * SS)
    f_lab = font(13 * SS)
    f_ref = font(11 * SS)
    f_note = font(15 * SS)

    d.text((S(60), S(36)), "Phase Transducer-CTRL  控制板布局（真实布线）", font=f_title, fill=(20, 27, 36))
    d.text((S(60), S(82)), "120 × 80 mm / 2 层 / 1.6 mm FR-4 / 12 网全通 / 24 过孔 · 电气数值待标定", font=f_sub, fill=(200, 40, 40))

    sc = 12.0
    ox, oy = 150, 150
    bw, bh = B.BOARD_W * sc, B.BOARD_H * sc

    def P(x, y):
        return (S(ox + x * sc), S(oy + (B.BOARD_H - y) * sc))

    # 板体（圆角视觉用矩形 + 四角装饰）
    d.rectangle([S(ox), S(oy), S(ox + bw), S(oy + bh)], fill=(13, 58, 35), outline=(60, 150, 100), width=S(2))
    for hx, hy in B.MOUNTS:
        x, y = P(hx, hy)
        r = S(B.MOUNT_HOLE_D / 2 * sc)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(246, 248, 251), outline=(180, 190, 200), width=S(2))
        r2 = S(2.35*sc)
        d.ellipse([x-r2, y-r2, x+r2, y+r2], outline=(190, 150, 60), width=S(2))

    # 分区虚线
    for zk, (name, zx, zy, zw, zh) in B.ZONES.items():
        x0, y0 = P(zx, zy + zh)
        x1, y1 = P(zx + zw, zy)
        for xx in range(x0, x1, S(10)):
            d.line([(xx, y0), (min(xx + S(6), x1), y0)], fill=(80, 120, 95), width=S(1))
        for xx in range(x0, x1, S(10)):
            d.line([(xx, y1), (min(xx + S(6), x1), y1)], fill=(80, 120, 95), width=S(1))
        for yy in range(y0, y1, S(10)):
            d.line([(x0, yy), (x0, min(yy + S(6), y1))], fill=(80, 120, 95), width=S(1))
        for yy in range(y0, y1, S(10)):
            d.line([(x1, yy), (x1, min(yy + S(6), y1))], fill=(80, 120, 95), width=S(1))
        d.text((x0 + S(5), y0 + S(3)), f"{zk} {name}", font=f_lab, fill=(150, 190, 160))

    # 走线：bottom 先（暗），top 后（亮）
    def line_seg(seg, color, alpha_width=1.0):
        x1, y1 = P(seg["x1"], seg["y1"])
        x2, y2 = P(seg["x2"], seg["y2"])
        w = max(1, S(seg["width"] * sc * alpha_width))
        d.line([(x1, y1), (x2, y2)], fill=color, width=w)

    for seg in route["segments"]:
        if seg["layer"] == "bottom":
            line_seg(seg, (96, 84, 38), 1.0)
    for seg in route["segments"]:
        if seg["layer"] == "top":
            line_seg(seg, (214, 168, 64), 1.0)
    for v in route["vias"]:
        x, y = P(v["x"], v["y"])
        r = S(v["d"] / 2 * sc)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(214, 168, 64), outline=(255, 220, 120), width=S(1))
        r2 = S(v["drill"] / 2 * sc)
        d.ellipse([x-r2, y-r2, x+r2, y+r2], fill=(13, 58, 35))

    # 焊盘（在走线上）
    for p in B.all_pads():
        x, y = P(p.x, p.y)
        w, h = p.w * sc, p.h * sc
        if p.shape == "circle":
            r = S(w / 2)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(240, 196, 92), outline=(255, 228, 150), width=S(1))
            if p.drill:
                r2 = S(p.drill / 2 * sc)
                d.ellipse([x-r2, y-r2, x+r2, y+r2], fill=(13, 58, 35))
        else:
            d.rectangle([x-S(w/2), y-S(h/2), x+S(w/2), y+S(h/2)],
                        fill=(240, 196, 92), outline=(255, 228, 150), width=S(1))

    # 元件丝印包络 + 位号
    for c in B.C:
        x0, y0 = P(c.x - c.w/2, c.y + c.h/2)
        x1, y1 = P(c.x + c.w/2, c.y - c.h/2)
        d.rectangle([x0, y0, x1, y1], outline=(226, 232, 238), width=S(1))
        tx, ty = P(c.x, c.y)
        d.text((tx - S(6), ty - S(7)), c.ref, font=f_ref, fill=(245, 248, 250))

    # 尺寸标注
    yb = oy + bh + 45
    d.line([S(ox), S(yb), S(ox+bw), S(yb)], fill=(70, 90, 110), width=S(2))
    for x in (ox, ox+bw):
        d.line([S(x), S(yb-8), S(x), S(yb+8)], fill=(70, 90, 110), width=S(2))
    d.text((S(ox+bw/2-30), S(yb+10)), "120.00 mm", font=f_note, fill=(40, 60, 80))
    xl = ox - 45
    d.line([S(xl), S(oy), S(xl), S(oy+bh)], fill=(70, 90, 110), width=S(2))
    for y in (oy, oy+bh):
        d.line([S(xl-8), S(y), S(xl+8), S(y)], fill=(70, 90, 110), width=S(2))
    d.text((S(xl-18), S(oy+bh/2-20)), "80.00", font=f_note, fill=(40, 60, 80))

    d.text((S(60), S(H-60)),
           "图例：亮金=顶层走线  暗金=底层走线  圆点=过孔  白框=丝印  黄块=焊盘  ·  布线：双层 A* 栅格 0.25 mm",
           font=f_note, fill=(70, 85, 100))

    img = img.resize((W, H), Image.LANCZOS)
    out = ROOT / "Phase Transducer-CTRL-LAYOUT.png"
    img.save(out)
    print("WROTE", out, out.stat().st_size)


if __name__ == "__main__":
    main()
