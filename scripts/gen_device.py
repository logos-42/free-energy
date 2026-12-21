"""Phase Transducer 整机 3D v2 —— 高细节可渲染模型（sculta 生成器）。

输出：transducer.sculta / transducer_exploded.sculta（单位 mm）
结构：底座+支脚+铭牌、玻璃罩+顶盖、谐振器、绕线调制线圈、读出环、
     相位源陶瓷绝缘栈、控制 PCB（嵌入 pcb_model）、彩色线缆。
所有电气数值仍待标定；这是几何示意，不是加工图。
"""

from __future__ import annotations
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[1]
PCB_SRC = ROOT / "PCB" / "src"
sys.path.insert(0, str(PCB_SRC))
sys.path.insert(0, str(HERE))
import sculta_mats as M  # noqa: E402
from pcb_model import build_parts as pcb_parts  # noqa: E402

ROUTE = None
_rp = ROOT / "PCB" / "route.json"
if _rp.exists():
    ROUTE = json.loads(_rp.read_text(encoding="utf-8"))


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


def bezier(p0, p1, p2, p3, n=56):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
        y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
        z = u**3*p0[2] + 3*u*u*t*p1[2] + 3*u*t*t*p2[2] + t**3*p3[2]
        out.append((x, y, z))
    return out


def bolt(b, x, y, ztop, r=3.4, h=2.5, mat="steel", group="hardware"):
    b.add(f"{cyl(r, ztop, ztop+h, x, y, segs=32)} | cut({cyl(r*0.45, ztop+h-0.8, ztop+h+0.1, x, y, segs=6)})",
          mat, group, smooth=30)
    b.add(cyl(r*0.40, ztop+h-0.75, ztop+h+0.05, x, y, segs=6), "dark_steel", group, smooth=25)


def build(exploded=False):
    b = Builder()
    Z = {"base": 0.0, "pcb": 30.0 if exploded else 0.0,
         "mod": -10.0 if exploded else 0.0,
         "res": 34.0 if exploded else 0.0,
         "read": 52.0 if exploded else 0.0,
         "lid": 80.0 if exploded else 0.0,
         "src": 80.0 if exploded else 0.0}
    header = [
        "# Phase Transducer 相位参量共振换能器 —— 高细节整机模型（v2，服务器生成）",
        "# units mm; Z 轴为对称轴；电气数值待标定；几何示意非加工图",
        "units(\"mm\")",
    ]
    b.lines = header[:]

    # ---------------- 底座与支脚
    b.add("revolve([(0,0),(108,0),(116,0),(120,2.5),(120,6),(117,8),(0,8)], segs=128)",
          "alu", "base", smooth=35)
    b.add(pipe(122, 118, 5.95, 10.45, segs=128), "dark_steel", "base", smooth=35)
    b.add(torus(119.0, 0.7, 5.0, segs=128, rings=16), "steel", "base", smooth=35)
    for a in range(45, 360, 90):
        th = math.radians(a)
        x, y = 96*math.cos(th), 96*math.sin(th)
        b.add(cyl(11, -12, -4, x, y, segs=48), "rubber", "feet", smooth=35)
        b.add(torus(10.7, 0.55, -10, x, y, segs=48, rings=16), "rubber", "feet", smooth=30)
        b.add(torus(10.7, 0.55, -7, x, y, segs=48, rings=16), "rubber", "feet", smooth=30)
        b.add(pipe(10, 8.2, -5.2, -3.0, x, y, segs=48), "steel", "feet", smooth=35)
        b.add(cyl(6.5, -3.0, -0.6, x, y, segs=6), "dark_steel", "feet", smooth=30)
        b.add(cyl(9, -0.8, 0.0, x, y, segs=36), "steel", "feet", smooth=30)
    for k in range(12):
        th = math.radians(15 + 30*k)
        bolt(b, 110*math.cos(th), 110*math.sin(th), 8.0, r=3.2, h=2.4, mat="steel", group="base_hw")

    # 铭牌（顶部前端，避开 PCB）
    b.add(box(60, 15, 1.2, 0, -86, 8.6), "label_plate", "annot", smooth=25)
    # 文字放在上表面（+Z 朝向）
    b.add('text3d("Phase Transducer", height=7, depth=0.5) | move(-16,-88,9.3)', "label_ink", "annot")
    b.add('text3d("PHASE PARAMETRIC TRANSDUCER", height=1.7, depth=0.25) | move(-27,-92,9.3)', "label_ink", "annot")

    # ---------------- 嵌入控制 PCB（真实布线）
    zpcb = 16.0 + Z["pcb"]
    for expr, mat_key, grp, sm in pcb_parts(ox=-60.0, oy=-40.0, oz=zpcb,
                                             group="pcb", route=ROUTE, include_silk=True):
        b.add(expr, mat_key, grp, sm)
    # 支撑柱（爆炸图中随底座保留）
    for sx in (-56, 56):
        for sy in (-36, 36):
            b.add(pipe(6, 3.4, 8, 10.5, sx, sy, segs=32), "brass", "pcb_hw", smooth=30)
            b.add(cyl(3.2, 10.5, 16.0, sx, sy, segs=24), "steel", "pcb_hw", smooth=30)
            b.add(cyl(3.2, 17.6, 19.6, sx, sy, segs=24), "steel", "pcb_hw", smooth=30)

    # ---------------- 玻璃罩与顶盖
    if not exploded:
        b.add("revolve([(108,8),(111,8),(112,9),(112,157),(111,158),(108,158),(108,8)], segs=128)",
              "glass", "shell", smooth=35)
    else:
        b.add(pipe(112, 108, 8, 158, x=330, y=0, segs=128), "glass", "shell", smooth=35)
    b.add(pipe(114, 108, 8, 12, segs=128), "alu", "shell", smooth=35)
    b.add(pipe(114, 108, 157, 161, segs=128), "alu", "shell", smooth=35)

    zlid = Z["lid"]
    # 顶盖改为金属环 + 中央玻璃观察窗（能看清内部谐振器与线圈）
    b.add(f"pipe(112,62,5,segs=128) | cut(cyl(3.2,12,segs=32) | move(38,0,0)) | move(0,0,{158+zlid:.3f})",
          "alu", "lid", smooth=35)
    b.add(f"cyl(62.0,1.0,segs=128) | move(0,0,{160.5+zlid:.3f})", "glass", "lid", smooth=35)
    b.add(pipe(116, 112, 158+zlid, 165+zlid, segs=128), "dark_steel", "lid", smooth=35)
    for k in range(3):
        th = math.radians(60+120*k)
        b.add(tube([(62*math.cos(th),62*math.sin(th),163+zlid),
                    (24*math.cos(th),24*math.sin(th),165+zlid)], 1.8, 30), "steel", "lid")
    for k in range(8):
        th = math.radians(22.5 + 45*k)
        bolt(b, 104*math.cos(th), 104*math.sin(th), 163+zlid, r=3.0, h=2.3, mat="steel", group="lid_hw")
    # 电缆穿墙套管
    b.add(pipe(5.2, 2.2, 158+zlid, 166+zlid, 38, 0, segs=32), "ptfe", "lid", smooth=30)
    b.add(pipe(7.5, 5.0, 166+zlid, 168+zlid, 38, 0, segs=32), "brass", "lid", smooth=30)

    # ---------------- 谐振器
    zr = Z["res"]
    b.add("revolve([(0,8),(18,8),(18,11),(11,12.5),(9,15),(9,40),(7.5,42),(7.5,80),(10,82),(10,88),(0,88)], segs=96)",
          "dark_steel", "resonator", smooth=35)
    b.add(f"revolve([(0,85),(11,85),(14,86.5),(14,93),(12,95),(0,95)], segs=96) | move(0,0,{zr:.3f})",
          "brass", "resonator", smooth=35)
    for k in range(4):
        th = math.radians(90*k)
        # 局部旋转后再平移
        b.add(f"box(38,6,6) | bevel(all,0.8) | rot(0,0,{math.degrees(th):.3f}) | move({31*math.cos(th):.3f},{31*math.sin(th):.3f},{90+zr:.3f})",
              "brass", "resonator", smooth=30)
    b.add(torus(58, 9, 90+zr, segs=112, rings=48), "brass", "resonator", smooth=35)
    # 相位波螺旋（沿环面绕行）
    pts = []
    for i in range(201):
        th = 2*math.pi*i/200
        phi = 4*th
        rr = 58 + 10.15*math.cos(phi)
        pts.append((rr*math.cos(th), rr*math.sin(th), 90+zr + 10.15*math.sin(phi)))
    b.add(tube(pts, 0.72, 35), "cyan_emit", "resonator")

    # ---------------- 调制线圈（绕线）
    zm = Z["mod"]
    # 外线圈骨架
    b.add(pipe(80.5, 76.5, 78+zm, 102+zm, segs=128), "brown_phenolic", "modulator", smooth=35)
    for zf in (78+zm, 100+zm):
        b.add(pipe(88, 79, zf, zf+2.0, segs=128), "brown_phenolic", "modulator", smooth=35)
    for i in range(10):
        b.add(torus(84, 0.86, 81.5+zm + i*1.78, segs=96, rings=16), "copper_wire", "modulator", smooth=35)
    # 内线圈骨架与绕组
    b.add(pipe(41.5, 37.5, 78+zm, 102+zm, segs=96), "brown_phenolic", "modulator", smooth=35)
    for zf in (78+zm, 100+zm):
        b.add(pipe(42, 36, zf, zf+2.0, segs=96), "brown_phenolic", "modulator", smooth=35)
    for i in range(8):
        b.add(torus(39, 1.15, 81.5+zm + i*2.2, segs=96, rings=16), "copper_wire", "modulator", smooth=35)
    # 内线圈支撑（中心柱到内骨架）
    for k in range(3):
        th = math.radians(30+120*k)
        b.add(tube([(9*math.cos(th),9*math.sin(th),79+zm),
                    (37*math.cos(th),37*math.sin(th),79+zm)], 1.4, 30), "steel", "modulator")
    # 外线圈支柱
    for k in range(4):
        th = math.radians(45+90*k)
        x, y = 93*math.cos(th), 93*math.sin(th)
        b.add(cyl(2.2, 8, 78+zm, x, y, segs=24), "dark_steel", "modulator", smooth=30)
        b.add(cyl(4.0, 8, 9.5, x, y, segs=24), "steel", "modulator", smooth=30)
        bolt(b, x, y, 78+zm, r=2.6, h=2.0, mat="brass", group="modulator")
    # 外线圈端子
    for a in (60, 75):
        th = math.radians(a)
        x, y = 83*math.cos(th), 83*math.sin(th)
        b.add(cyl(2.0, 102+zm, 106+zm, x, y, segs=24), "brass", "modulator", smooth=30)
        b.add(torus(1.8, 0.35, 106+zm, x, y, segs=24, rings=10), "gold", "modulator", smooth=25)

    # ---------------- 读出环
    zrd = Z["read"]
    b.add(pipe(74, 71, 113+zrd, 119+zrd, segs=128), "pcb_green", "readout", smooth=35)
    for ro, ri in ((73.7, 73.2), (72.2, 71.7)):
        b.add(pipe(ro, ri, 119.01+zrd, 119.09+zrd, segs=128), "trace", "readout", smooth=30)
    for k in range(4):
        th = math.radians(90*k)
        x, y = 72*math.cos(th), 72*math.sin(th)
        xi, yi = 64*math.cos(th), 64*math.sin(th)
        b.add(tube([(x,y,116+zrd),(xi,yi,116+zrd)], 1.2, 30), "brass", "readout")
        b.add(f"sphere(2.2) | move({xi:.3f},{yi:.3f},{116+zrd:.3f})", "gold", "readout", smooth=35)
    for k in range(8):
        th = math.radians(22.5+45*k)
        x, y = 72.3*math.cos(th), 72.3*math.sin(th)
        b.add(f"box(2.0,1.1,0.45) | rot(0,0,{math.degrees(th)+90:.3f}) | move({x:.3f},{y:.3f},{119.25+zrd:.3f})",
              "smd_white", "readout", smooth=25)
    if not exploded:
        for k in range(4):
            th = math.radians(45+90*k)
            x, y = 72.5*math.cos(th), 72.5*math.sin(th)
            b.add(cyl(1.5, 119+zrd, 158, x, y, segs=24), "steel", "readout", smooth=30)

    # ---------------- 相位源
    zs = Z["src"]
    b.add(pipe(24, 8, 163+zs, 168+zs, segs=96), "alu", "source", smooth=35)
    stack = [(13, 2.5, 169.25), (15, 1.5, 171.25), (10.5, 2.3, 173.15),
             (13.2, 1.5, 175.05), (9.5, 2.2, 176.9), (12, 1.4, 178.7), (7.6, 2.4, 180.6)]
    for r, h, zc in stack:
        b.add(cyl(r, zc-h/2+zs, zc+h/2+zs, segs=48), "ceramic", "source", smooth=35)
    b.add(cyl(6.5, 181.8+zs, 185.8+zs, segs=40), "brass", "source", smooth=35)
    b.add(cyl(2.2, 185.8+zs, 215.8+zs, segs=32), "steel", "source", smooth=35)
    b.add(f"cone(2.2,4.8,3.5,segs=32) | move(0,0,{211+zs:.3f})", "gold", "source", smooth=35)
    b.add(f"sphere(5) | move(0,0,{216+zs:.3f})", "gold_emit", "source", smooth=40)
    b.add(torus(30, 2.8, 174+zs, segs=96, rings=32), "gold_emit", "source", smooth=35)
    for a in (90, 210, 330):
        th = math.radians(a)
        b.add(tube([(30*math.cos(th),30*math.sin(th),174+zs),
                    (18*math.cos(th),18*math.sin(th),178+zs),
                    (6*math.cos(th),6*math.sin(th),183+zs)], 0.9, 30), "brass", "source")

    # ---------------- 线缆
    if not exploded:
        # 相位源供电：PCB J1 -> 顶盖穿墙 -> 陶瓷座
        p1 = bezier((-8,18,27), (2,26,82), (20,12,141), (38,0,165))
        b.add(tube(p1, 2.0, 35), "orange_cable", "wiring")
        p2 = bezier((38,0,168), (28,1,176), (14,1,181), (6.5,0,183.8))
        b.add(tube(p2, 1.7, 35), "orange_cable", "wiring")
        # 调制线圈双线：外线圈端子 -> J2
        p3 = bezier((35.3,75.6,105), (55,80,100), (75,55,42), (52,25,27))
        b.add(tube(p3, 1.3, 35), "red_cable", "wiring")
        p4 = bezier((21.6,80.7,105), (40,95,99), (70,60,44), (50,22,27))
        b.add(tube(p4, 1.3, 35), "black_cable", "wiring")
        # 读出排线：读出环 -> J4
        p5 = bezier((62.4,-36,116), (55,-46,80), (45,-35,45), (48,-2,27))
        b.add(tube(p5, 1.5, 35), "green_cable", "wiring")
        p6 = bezier((61,-36.8,116), (53,-47,80), (43,-36,45), (47,-3,27))
        b.add(tube(p6, 1.1, 35), "white_cable", "wiring")

    return b


if __name__ == "__main__":
    build(False).write(ROOT / "transducer.sculta", "# Phase Transducer v2 整机（服务器生成）\n")
    build(True).write(ROOT / "transducer_exploded.sculta", "# Phase Transducer v2 爆炸视图（服务器生成）\n")
