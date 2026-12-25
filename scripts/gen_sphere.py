"""Phase Transducer 球形相位共振换能器 —— 3D 模型生成器（sculta，服务器端生成）。

几何依据：docs/wiki/design-spherical-phase-resonator.md
  R=100 mm 金属薄壳球（壁厚 3.5 mm），赤道法兰螺栓、顶部玻璃观察窗、
  三个径向端口、内部谐振环/2ω0 调制绕组/读出环/相位源，底座 + 控制 PCB。
输出（单位 mm，Z 轴为对称轴）：
  sphere_transducer.sculta            闭合球壳整机
  sphere_transducer_cutaway.sculta    去掉 +X 半边球壳的剖切图（看内部）
  sphere_transducer_exploded.sculta   上半球抬起的爆炸图
"""

from __future__ import annotations
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[1]
PCB_SRC = ROOT / "scripts"
sys.path.insert(0, str(PCB_SRC))
sys.path.insert(0, str(HERE))
import sculta_mats as M  # noqa: E402
from pcb_model import build_parts as pcb_parts  # noqa: E402

ROUTE = None
_rp = ROOT / "pcb" / "route.json"
if _rp.exists():
    ROUTE = json.loads(_rp.read_text(encoding="utf-8"))

R_OUT = 100.0
R_IN = 96.5
CZ = 140.0          # 球心高度
BASE_R = 155.0
PCB_Z = 17.5
PCB_CY = -88.0


class Builder:
    def __init__(self):
        self.lines = []
        self.n = 0

    def add(self, expr, mat, group, smooth=None):
        self.n += 1
        name = f"p{self.n:04d}"
        s = f"{name} = {expr} | {M.MATS[mat]}"
        if smooth is not None:
            s += f" | smooth({smooth})"
        s += f' | group("{group}")'
        self.lines.append(s)

    def write(self, path, header):
        path.write_text(header + "\n" + "\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"WROTE {path} parts={self.n}")


def cyl(r, z0, z1, x=0.0, y=0.0, segs=48):
    return f"cyl({r:.3f},{z1-z0:.3f},segs={segs}) | move({x:.3f},{y:.3f},{(z0+z1)/2:.3f})"


def pipe(ro, ri, z0, z1, x=0.0, y=0.0, segs=96):
    return f"pipe({ro:.3f},{ri:.3f},{z1-z0:.3f},segs={segs}) | move({x:.3f},{y:.3f},{(z0+z1)/2:.3f})"


def torus(R, r, z, x=0.0, y=0.0, segs=96, rings=32):
    return f"torus({R:.3f},{r:.3f},segs={segs},rings={rings}) | move({x:.3f},{y:.3f},{z:.3f})"


def box(w, h, d, x, y, z, ang=0.0):
    s = f"box({w:.3f},{h:.3f},{d:.3f})"
    if abs(ang) > 1e-9:
        s += f" | rot(0,0,{ang:.3f})"
    return s + f" | move({x:.3f},{y:.3f},{z:.3f})"


def tube(points, r, smooth=30):
    ps = ",".join(f"({x:.3f},{y:.3f},{z:.3f})" for x, y, z in points)
    return f"tube([{ps}], r={r:.3f}) | smooth({smooth})"


def bezier(p0, p1, p2, p3, n=44):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
        y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
        z = u**3*p0[2] + 3*u*u*t*p1[2] + 3*u*t*t*p2[2] + t**3*p3[2]
        out.append((x, y, z))
    return out


def helix_ring(R, a, zc, turns, npts=24, phase=0.0):
    pts = []
    total = turns * npts
    for i in range(total + 1):
        th = 2 * math.pi * i / total + phase
        ph = 2 * math.pi * turns * i / total
        rr = R + a * math.cos(ph)
        pts.append((rr * math.cos(th), rr * math.sin(th), zc + a * math.sin(ph)))
    return pts


def bolt(b, x, y, ztop, r=3.4, h=2.5, mat="steel", group="hardware"):
    b.add(f"{cyl(r, ztop, ztop+h, x, y, segs=32)} | cut({cyl(r*0.45, ztop+h-0.8, ztop+h+0.1, x, y, segs=6)})",
          mat, group, smooth=30)
    b.add(cyl(r*0.40, ztop+h-0.75, ztop+h+0.05, x, y, segs=6), "dark_steel", group, smooth=25)


def build(mode="closed"):
    """mode: closed | cutaway | exploded"""
    b = Builder()
    header = [
        f"# Phase Transducer 球形相位共振换能器（R=100 mm，{mode}）",
        "# units mm; Z 轴为对称轴; 几何示意，不是加工图；电气数值待标定",
        'units("mm")',
    ]
    b.lines = header[:]
    cut_x = mode == "cutaway"
    lifted = 90.0 if mode == "exploded" else 0.0

    # ---------------- 底座与支脚
    b.add("revolve([(0,0),(142,0),(150,2),(154,6),(154,13),(150,17),(0,17)], segs=128)",
          "alu", "base", smooth=35)
    b.add(pipe(158, 152, 5.0, 9.5, segs=128), "dark_steel", "base", smooth=35)
    b.add(torus(152.5, 0.8, 11.0, segs=128, rings=16), "brass", "base", smooth=35)
    for k in range(4):
        th = math.radians(45 + 90 * k)
        x, y = 122 * math.cos(th), 122 * math.sin(th)
        b.add(cyl(14, -8, 0, x, y, segs=48), "rubber", "feet", smooth=35)
        b.add(torus(13.5, 0.7, -6, x, y, segs=48, rings=16), "rubber", "feet", smooth=30)
        b.add(pipe(12, 9.5, -3.0, -1.0, x, y, segs=48), "steel", "feet", smooth=35)
    for k in range(12):
        th = math.radians(15 + 30 * k)
        bolt(b, 138 * math.cos(th), 138 * math.sin(th), 17.0, r=3.2, h=2.4, mat="steel", group="base_hw")

    # ---------------- 球托（三点/四点支撑环）
    zt = CZ - math.sqrt(R_OUT**2 - 64.0**2)   # 支撑环接触高度
    b.add(torus(64.0, 5.2, zt, segs=112, rings=32), "brass", "cradle", smooth=35)
    b.add(pipe(70, 57, 17.2, 21.5, segs=96), "dark_steel", "cradle", smooth=35)
    for k in range(4):
        th = math.radians(45 + 90 * k)
        x, y = 64 * math.cos(th), 64 * math.sin(th)
        b.add(cyl(4.2, 21.0, zt - 2.0, x, y, segs=32), "steel", "cradle", smooth=30)
        b.add(f"sphere(6.0) | move({x:.3f},{y:.3f},{zt-1.0:.3f})", "brass", "cradle", smooth=35)
    # 铭牌
    b.add(box(96, 14, 1.2, 0, 122, 17.6), "label_plate", "annot", smooth=25)
    b.add('text3d("PHASE TRANSDUCER", height=5.5, depth=0.5) | move(-50,119,18.2)', "label_ink", "annot")
    b.add('text3d("SPHERE R100 MM  F1.31 GHZ", height=1.9, depth=0.25) | move(-50,115.5,18.2)', "label_ink", "annot")

    # ---------------- 控制 PCB（嵌入底座前部，真实布线）
    for expr, mat_key, grp, sm in pcb_parts(ox=-60.0, oy=PCB_CY - 40.0, oz=PCB_Z,
                                             group="pcb", route=ROUTE, include_silk=True):
        b.add(expr, mat_key, grp, sm)
    for sx in (-56, 56):
        for sy in (PCB_CY - 36, PCB_CY + 36):
            b.add(pipe(6, 3.4, 17, 20.5, sx, sy, segs=32), "brass", "pcb_hw", smooth=30)
            b.add(cyl(3.2, 20.5, 22.0, sx, sy, segs=24), "steel", "pcb_hw", smooth=30)

    # ---------------- 球壳（上下半球 + 赤道法兰）
    def shell_expr(hemi):
        if hemi == "lower":
            s = (f"sphere({R_OUT}, segs=96) | cut(sphere({R_IN}, segs=96)) "
                 f"| cut(box(240,240,300) | move(0,0,150))")
        else:
            s = (f"sphere({R_OUT}, segs=96) | cut(sphere({R_IN}, segs=96)) "
                 f"| cut(box(240,240,300) | move(0,0,-150)) "
                 f"| cut(cyl(24,60,segs=64) | move(0,0,100))")
        if cut_x:
            s += " | cut(box(190,280,320) | move(115,0,0))"
        return s

    if cut_x:
        # 剖切：只保留 x <= 20 的球壳
        b.add(shell_expr("lower") + f" | move(0,0,{CZ:.3f})", "copper", "shell", smooth=35)
        b.add(shell_expr("upper") + f" | move(0,0,{CZ:.3f})", "copper", "shell", smooth=35)
    else:
        b.add(shell_expr("lower") + f" | move(0,0,{CZ:.3f})", "copper", "shell", smooth=35)
        b.add(shell_expr("upper") + f" | move(0,0,{CZ + lifted:.3f})", "copper", "shell", smooth=35)

    # 赤道法兰（上下各一圈，避开剖切）
    if cut_x:
        # 半环用 pipe 表示不好截断，直接用细管沿弧线画法兰
        pts_f = [(104 * math.cos(math.radians(a)), 104 * math.sin(math.radians(a)), CZ - 2.2)
                 for a in range(95, 266, 6)]
        pts_f2 = [(104 * math.cos(math.radians(a)), 104 * math.sin(math.radians(a)), CZ + 2.2)
                  for a in range(95, 266, 6)]
        b.add(f"tube([{','.join(f'({x:.3f},{y:.3f},{z:.3f})' for x,y,z in pts_f)}], r=4.0) | smooth(35)",
              "dark_steel", "flange")
        b.add(f"tube([{','.join(f'({x:.3f},{y:.3f},{z:.3f})' for x,y,z in pts_f2)}], r=4.0) | smooth(35)",
              "brass", "flange")
    else:
        b.add(torus(103.5, 4.2, CZ - 2.4, segs=128, rings=24), "dark_steel", "flange", smooth=35)
        b.add(torus(103.5, 4.2, CZ + 2.4 + lifted, segs=128, rings=24), "brass", "flange", smooth=35)
        for k in range(16):
            th = math.radians(11.25 + 22.5 * k)
            x, y = 103.5 * math.cos(th), 103.5 * math.sin(th)
            if lifted > 0 and k % 2 == 0:
                continue
            ztop = CZ + 7.0 + lifted
            b.add(cyl(3.0, CZ + 6.0 + lifted, ztop, x, y, segs=6), "steel", "flange_hw", smooth=25)
            b.add(cyl(1.8, ztop, ztop + 1.8, x, y, segs=6), "brass", "flange_hw", smooth=25)

    # 顶部观察窗：玻璃圆盘 + 黄铜压环 + 3 根保护条
    zwin = CZ + math.sqrt(R_OUT**2 - 24.0**2) + lifted   # ~237
    b.add(f"cyl(24.0,2.0,segs=64) | move(0,0,{zwin+0.2:.3f})", "glass", "window", smooth=35)
    b.add(torus(24.2, 3.0, zwin + 0.8, segs=96, rings=24), "brass", "window", smooth=35)
    for k in range(3):
        th = math.radians(30 + 120 * k)
        b.add(tube([(24.0*math.cos(th), 24.0*math.sin(th), zwin + 1.0),
                    (11.0*math.cos(th), 11.0*math.sin(th), zwin + 1.2)], 1.3, 30),
              "steel", "window")

    # ---------------- 径向端口（3 个：泵浦 / 调制 / 读出；下半球，elevation=-10°）
    ports = [(60.0, -10.0, "gold_emit", "PORT-PUMP"),
             (180.0, -10.0, "gold", "PORT-MOD"),
             (300.0, -10.0, "gold", "PORT-READ")]
    if cut_x:
        ports = [p for p in ports if math.cos(math.radians(p[0])) < 0.0]
    for az, el, mat, _name in ports:
        a, e = math.radians(az), math.radians(el)
        u = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
        def pt(r):
            return (CZ * 0 + r * u[0], r * u[1], CZ + r * u[2])
        p0, p1, p2 = pt(R_IN - 12), pt(R_OUT + 10), pt(R_OUT + 16)
        b.add(tube([p0, pt(R_OUT + 1)], 7.2, 30), "brass", "ports")
        b.add(tube([pt(R_OUT - 2), pt(R_OUT + 8)], 9.5, 30), "dark_steel", "ports")
        b.add(tube([pt(R_OUT + 8), pt(R_OUT + 15)], 3.0, 30), "brass", "ports")
        b.add(f"sphere(2.4) | move({p2[0]:.3f},{p2[1]:.3f},{p2[2]:.3f})", mat, "ports", smooth=35)

    # ---------------- 内部：中心轴、相位源、谐振环、绕组、读出环
    b.add(pipe(7.0, 4.6, 46, 128, segs=48), "dark_steel", "resonator", smooth=30)
    # 底部穿墙套管
    b.add(pipe(15.0, 9.5, CZ - R_OUT - 10.0, CZ - R_OUT + 2.0, segs=48), "brass", "gland", smooth=30)
    b.add(torus(12.4, 1.2, CZ - R_OUT - 8.0, segs=48, rings=12), "brass", "gland", smooth=30)

    # 相位源陶瓷绝缘栈（中心轴下部）
    stack = [(13.0, 4.0, 72.0), (11.0, 3.2, 75.8), (12.5, 4.0, 79.6),
             (10.0, 3.2, 83.4), (11.5, 4.0, 87.2), (9.0, 3.0, 90.8)]
    for r, h, zc in stack:
        b.add(cyl(r, zc - h / 2, zc + h / 2, segs=48), "ceramic", "source", smooth=35)
    b.add(cyl(7.5, 92.5, 97.0, segs=40), "brass", "source", smooth=35)
    b.add(f"sphere(5.0) | move(0,0,99.5)", "gold_emit", "source", smooth=40)

    # 谐振环（黄铜，Ø100）
    b.add(torus(50.0, 7.5, CZ, segs=128, rings=40), "brass", "resonator", smooth=35)
    for k in range(4):
        th = math.radians(90 * k)
        b.add(box(34, 5.5, 5.5, 27 * math.cos(th), 27 * math.sin(th), CZ, ang=90 * k),
              "brass", "resonator", smooth=30)
    b.add(cyl(10.0, CZ - 10, CZ + 10, segs=48), "brass", "resonator", smooth=35)
    # 相位波螺旋（沿环面）
    b.add(tube(helix_ring(50.0, 8.0, CZ, 4, npts=32), 0.62, 35), "cyan_emit", "resonator")

    # 2ω0 调制绕组（上下两对环形骨架 + 铜线螺旋）
    for zc in (CZ + 23.0, CZ - 23.0):
        b.add(torus(66.0, 5.0, zc, segs=128, rings=24), "brown_phenolic", "modulation", smooth=35)
        b.add(tube(helix_ring(66.0, 5.2, zc, 10, npts=25), 0.95, 35), "copper_wire", "modulation")
    for zc in (CZ + 20.0, CZ - 20.0):
        b.add(torus(30.0, 4.0, zc, segs=96, rings=20), "brown_phenolic", "modulation", smooth=35)
        b.add(tube(helix_ring(30.0, 4.2, zc, 8, npts=20), 0.78, 35), "copper_wire", "modulation")
    # 绕组支撑（3 根立柱）
    for k in range(3):
        th = math.radians(30 + 120 * k)
        b.add(tube([(66*math.cos(th), 66*math.sin(th), CZ - 23),
                    (66*math.cos(th), 66*math.sin(th), CZ + 23)], 1.6, 30),
              "steel", "modulation")

    # 读出环（PCB 环 + 走线 + SMD + 探针）
    zrd = CZ + 42.0
    b.add(pipe(58, 54, zrd, zrd + 3.5, segs=128), "pcb_green", "readout", smooth=35)
    b.add(pipe(57.6, 57.2, zrd + 3.55, zrd + 3.85, segs=128), "trace", "readout", smooth=30)
    b.add(pipe(55.8, 55.4, zrd + 3.55, zrd + 3.85, segs=128), "trace", "readout", smooth=30)
    for k in range(8):
        th = math.radians(22.5 + 45 * k)
        x, y = 56.0 * math.cos(th), 56.0 * math.sin(th)
        b.add(f"box(2.4,1.3,0.6) | rot(0,0,{math.degrees(th)+90:.3f}) | move({x:.3f},{y:.3f},{zrd+4.05:.3f})",
              "smd_white", "readout", smooth=25)
    for k in range(4):
        th = math.radians(45 + 90 * k)
        x, y = 48.0 * math.cos(th), 48.0 * math.sin(th)
        b.add(f"sphere(2.6) | move({x:.3f},{y:.3f},{zrd-1.5:.3f})", "gold", "readout", smooth=35)
        b.add(tube([(x, y, zrd), (58*math.cos(th), 58*math.sin(th), zrd + 1.7)], 1.2, 30),
              "brass", "readout")
    for k in range(3):
        th = math.radians(90 + 120 * k)
        b.add(tube([(10*math.cos(th), 10*math.sin(th), CZ + 10),
                    (54*math.cos(th), 54*math.sin(th), zrd)], 1.4, 30),
              "steel", "readout")

    # ---------------- 内部线束 + 底部电缆到 PCB
    if not cut_x:
        pass
    b.add(tube(bezier((48, 28, CZ - 23), (30, 28, CZ - 60), (12, 10, 66), (0, 0, 52)), 1.6, 35),
          "red_cable", "wiring")
    b.add(tube(bezier((-42, -28, CZ - 23), (-28, -24, CZ - 58), (-10, -8, 66), (0, 0, 52)), 1.6, 35),
          "black_cable", "wiring")
    b.add(tube(bezier((44, -34, CZ + 42), (26, -26, 96), (12, -10, 58), (0, 0, 47)), 1.4, 35),
          "green_cable", "wiring")
    # 底部电缆（到控制 PCB 上沿）
    b.add(tube(bezier((0, 0, CZ - R_OUT - 10), (4, -18, 22), (-30, -40, 20), (-42, PCB_CY + 42, 27)), 2.0, 35),
          "orange_cable", "wiring")
    b.add(tube(bezier((4, 2, CZ - R_OUT - 10), (12, -16, 23), (4, -36, 22), (0, PCB_CY + 42, 27)), 1.5, 35),
          "red_cable", "wiring")
    b.add(tube(bezier((-4, -2, CZ - R_OUT - 10), (-12, -16, 23), (18, -42, 21), (42, PCB_CY + 42, 27)), 1.5, 35),
          "green_cable", "wiring")

    return b


if __name__ == "__main__":
    out = ROOT / "assets"
    build("closed").write(out / "sphere_transducer.sculta", "# Phase Transducer spherical v1 (closed)\n")
    build("cutaway").write(out / "sphere_transducer_cutaway.sculta", "# Phase Transducer spherical v1 (cutaway)\n")
    build("exploded").write(out / "sphere_transducer_exploded.sculta", "# Phase Transducer spherical v1 (exploded)\n")
