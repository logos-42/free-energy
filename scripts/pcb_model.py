"""Phase Transducer 控制 PCB 3D 几何生成（sculta 表达式列表）。

生成内容：圆角板、安装孔环、全部 SMD/THT 焊盘、A* 走线（top/bottom）、过孔、
真实封装（QFP32/SOIC8/SOT23/SMA/端子/0603/SOD123/2512 含引脚与本体细节）。
可被独立 PCB 3D 与整机设备 3D 生成器共同调用（后者 ox=-60, oy=-40, oz=16）。
"""

from __future__ import annotations
import json
import math
import pathlib

import board_spec as B

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[1]


def rounded_rect_pts(ox, oy, w, h, r, n=8):
    pts = []
    cs = [(ox + w - r, oy + h - r, 0), (ox + r, oy + h - r, 90),
          (ox + r, oy + r, 180), (ox + w - r, oy + r, 270)]
    for cx, cy, a0 in cs:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    return pts


def fmt_pts(pts):
    return "[" + ",".join(f"({x:.3f},{y:.3f})" for x, y in pts) + "]"


def build_parts(ox=-60.0, oy=-40.0, oz=0.0, group="pcb", route=None,
                include_traces=True, include_silk=True, trace_surface="top"):
    """返回 [(expr, mat_key, group_name, smooth_angle_or_None), ...]。"""
    parts = []
    ztop = oz + B.THICK
    ztr = 0.055

    def add(expr, mat, grp=None, smooth=None):
        parts.append((expr, mat, grp or group, smooth))

    def box_expr(w, h, d, x, y, z, ang=0.0):
        s = f"box({w:.3f},{h:.3f},{d:.3f})"
        if abs(ang) > 1e-9:
            s += f" | rot(0,0,{ang:.3f})"
        return s + f" | move({x:.3f},{y:.3f},{z:.3f})"

    # ---- 板体（圆角 + 安装孔）
    pts = rounded_rect_pts(ox, oy, B.BOARD_W, B.BOARD_H, 3.0, n=8)
    holes = []
    for hx, hy in B.MOUNTS:
        holes.append(f"cyl({B.MOUNT_HOLE_D/2:.3f},{B.THICK+2.0:.3f},segs=32) | move({ox+hx:.3f},{oy+hy:.3f},{oz+B.THICK/2:.3f})")
    expr = (f"extrude2d({fmt_pts(pts)}, {oz:.3f}, {ztop:.3f})"
            f" | cut([" + ",".join(holes) + "])")
    add(expr, "pcb_green", group, smooth=25)

    # 安装孔铜环（上下）
    for hx, hy in B.MOUNTS:
        for zc in (ztop + 0.025, oz - 0.025):
            add(f"pipe(2.35,{B.MOUNT_HOLE_D/2:.3f},0.05,segs=36) | move({ox+hx:.3f},{oy+hy:.3f},{zc:.3f})",
                "pad_gold", group + "_copper", smooth=25)

    # ---- 焊盘
    for p in B.all_pads():
        px, py = ox + p.x, oy + p.y
        layers = [("top", ztop + 0.025), ("bottom", oz - 0.025)] if p.layer == "tht" else [("top", ztop + 0.025)]
        for side, zc in layers:
            if p.shape == "circle":
                ro = p.w / 2.0
                ri = p.drill / 2.0 if p.drill > 0 else ro
                if ri < ro - 0.05:
                    add(f"pipe({ro:.3f},{ri:.3f},0.05,segs=32) | move({px:.3f},{py:.3f},{zc:.3f})",
                        "pad_gold", group + "_pads", smooth=25)
                else:
                    add(f"cyl({ro:.3f},0.05,segs=32) | move({px:.3f},{py:.3f},{zc:.3f})",
                        "pad_gold", group + "_pads", smooth=25)
            else:
                add(box_expr(p.w, p.h, 0.05, px, py, zc), "pad_gold", group + "_pads")

    # ---- 走线与过孔
    if include_traces and route:
        for seg in route.get("segments", []):
            if seg["layer"] == "bottom" and trace_surface == "top":
                # still include bottom copper (hidden under board from above but visible in GLB)
                pass
            x1, y1 = ox + seg["x1"], oy + seg["y1"]
            x2, y2 = ox + seg["x2"], oy + seg["y2"]
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 1e-6:
                continue
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            zc = ztop + ztr / 2 if seg["layer"] == "top" else oz - ztr / 2
            add(box_expr(L + seg["width"] * 0.6, seg["width"], ztr, mx, my, zc, ang),
                "trace", group + "_traces")
        for v in route.get("vias", []):
            vx, vy = ox + v["x"], oy + v["y"]
            for zc in (ztop + 0.02, oz - 0.02):
                add(f"pipe({v['d']/2:.3f},{v['drill']/2:.3f},0.05,segs=24) | move({vx:.3f},{vy:.3f},{zc:.3f})",
                    "pad_gold", group + "_vias", smooth=25)

    # ---- 丝印外框（细白线）
    if include_silk:
        for c in B.C:
            cx, cy = ox + c.x, oy + c.y
            m = 0.35 if c.kind not in ("0603", "SOD123", "2512") else 0.18
            w, h = c.w + 2 * m, c.h + 2 * m
            d = 0.022
            zc = ztop + d / 2 + 0.006
            t = 0.12
            add(box_expr(w, t, d, cx, cy + h / 2, zc), "silk", group + "_silk")
            add(box_expr(w, t, d, cx, cy - h / 2, zc), "silk", group + "_silk")
            add(box_expr(t, h, d, cx - w / 2, cy, zc), "silk", group + "_silk")
            add(box_expr(t, h, d, cx + w / 2, cy, zc), "silk", group + "_silk")

    # ---- 元件本体
    for c in B.C:
        cx, cy = ox + c.x, oy + c.y
        zb = ztop
        k = c.kind

        def pitch_body(name):
            add(box_expr(c.w, c.h, 1.3, cx, cy, zb + 0.65) + " | bevel(all,0.25)", "epoxy", group + "_comp", smooth=30)

        if k == "QFP32":
            add(box_expr(c.w, c.h, 1.1, cx, cy, zb + 0.65) + " | bevel(all,0.22)", "epoxy", group + "_comp", smooth=30)
            add(box_expr(c.w - 1.0, c.h - 1.0, 0.12, cx, cy, zb + 1.25) + " | bevel(all,0.08)", "epoxy", group + "_comp", smooth=30)
            # pin1 dot + laser mark
            add(f"cyl(0.42,0.05,segs=20) | move({cx - c.w/2 + 1.25:.3f},{cy + c.h/2 - 1.25:.3f},{zb + 1.33:.3f})",
                "mark_white", group + "_comp", smooth=25)
            add(box_expr(c.w * 0.35, 0.55, 0.02, cx + 0.4, cy - 0.2, zb + 1.325), "mark_white", group + "_comp")
            # leads
            for p in B.pads_of(c):
                px, py = ox + p.x, oy + p.y
                if p.w > p.h:
                    add(box_expr(1.15, 0.30, 0.15, px, py, zb + 0.16), "solder", group + "_comp")
                else:
                    add(box_expr(0.30, 1.15, 0.15, px, py, zb + 0.16), "solder", group + "_comp")
        elif k == "SOIC8":
            add(box_expr(c.w, c.h, 1.0, cx, cy, zb + 0.55) + " | bevel(all,0.2)", "epoxy", group + "_comp", smooth=30)
            add(box_expr(c.w * 0.45, 0.5, 0.02, cx, cy + 0.9, zb + 1.06), "mark_white", group + "_comp")
            add(f"cyl(0.32,0.05,segs=18) | move({cx - c.w/2 + 0.9:.3f},{cy + c.h/2 - 0.8:.3f},{zb + 1.07:.3f})",
                "mark_white", group + "_comp", smooth=25)
            for p in B.pads_of(c):
                add(box_expr(1.15, 0.28, 0.14, ox + p.x, oy + p.y, zb + 0.15), "solder", group + "_comp")
        elif k == "SOT23":
            add(box_expr(c.w, c.h, 0.95, cx, cy, zb + 0.52) + " | bevel(all,0.18)", "epoxy", group + "_comp", smooth=30)
            add(box_expr(0.45, 0.45, 0.02, cx - 0.6, cy + 0.6, zb + 1.01), "mark_white", group + "_comp")
            for p in B.pads_of(c):
                add(box_expr(0.95, 0.26, 0.13, ox + p.x, oy + p.y, zb + 0.14), "solder", group + "_comp")
        elif k == "SMA":
            add(box_expr(8, 8, 0.85, cx, cy, zb + 0.425) + " | bevel(all,0.25)", "gold", group + "_comp", smooth=25)
            add(f"cyl(3.55,1.0,segs=40) | move({cx:.3f},{cy:.3f},{zb+1.35:.3f})", "gold", group + "_comp", smooth=35)
            add(f"pipe(2.90,1.95,5.2,segs=40) | move({cx:.3f},{cy:.3f},{zb+4.45:.3f})", "gold", group + "_comp", smooth=35)
            for zz in (3.0, 4.0, 5.0):
                z_thread = zb + zz
                add(f"torus(2.92,0.16,segs=48,rings=12) | move({cx:.3f},{cy:.3f},{z_thread:.3f})",
                    "gold", group + "_comp", smooth=30)
            add(f"pipe(1.95,1.15,5.2,segs=36) | move({cx:.3f},{cy:.3f},{zb+4.45:.3f})", "ptfe", group + "_comp", smooth=30)
            add(f"cyl(0.45,5.8,segs=18) | move({cx:.3f},{cy:.3f},{zb+4.5:.3f})", "gold", group + "_comp", smooth=25)
            add(f"torus(2.45,0.22,segs=48,rings=12) | move({cx:.3f},{cy:.3f},{zb+7.06:.3f})",
                "gold", group + "_comp", smooth=30)
        elif k in ("TERM2", "TERM4"):
            add(box_expr(c.w, c.h, 5.0, cx, cy, zb + 2.5) + " | bevel(all,0.55)", "term_green", group + "_comp", smooth=30)
            for p in B.pads_of(c):
                px, py = ox + p.x, oy + p.y
                add(f"cyl(1.55,0.45,segs=32) | move({px:.3f},{py:.3f},{zb+5.22:.3f})", "steel", group + "_comp", smooth=30)
                add(box_expr(2.0, 0.36, 0.08, px, py, zb + 5.48), "smd_black", group + "_comp")
                # wire entry
                add(box_expr(1.7, 0.35, 1.7, px, cy - c.h / 2 + 0.02, zb + 2.3), "smd_black", group + "_comp")
        elif k == "0603":
            add(box_expr(1.05, 0.78, 0.44, cx, cy, zb + 0.24), "smd_ceramic", group + "_comp")
            add(box_expr(0.32, 0.80, 0.48, cx - 0.70, cy, zb + 0.25), "solder", group + "_comp")
            add(box_expr(0.32, 0.80, 0.48, cx + 0.70, cy, zb + 0.25), "solder", group + "_comp")
        elif k == "SOD123":
            add(box_expr(2.2, 1.7, 1.05, cx, cy, zb + 0.56) + " | bevel(all,0.22)", "diode_body", group + "_comp", smooth=30)
            add(box_expr(0.95, 1.15, 0.36, cx - 1.38, cy, zb + 0.22), "solder", group + "_comp")
            add(box_expr(0.95, 1.15, 0.36, cx + 1.38, cy, zb + 0.22), "solder", group + "_comp")
            add(box_expr(0.26, 1.74, 1.07, cx - 0.82, cy, zb + 0.56), "mark_white", group + "_comp")
        elif k == "2512":
            add(box_expr(4.5, 2.6, 1.35, cx, cy, zb + 0.69) + " | bevel(all,0.3)", "smd_white", group + "_comp", smooth=30)
            add(box_expr(0.75, 2.75, 1.40, cx - 2.55, cy, zb + 0.71), "solder", group + "_comp")
            add(box_expr(0.75, 2.75, 1.40, cx + 2.55, cy, zb + 0.71), "solder", group + "_comp")
            add(box_expr(1.25, 1.65, 0.03, cx, cy, zb + 1.375), "smd_black", group + "_comp")
        else:
            raise ValueError(k)
    return parts
