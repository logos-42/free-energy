"""Phase Transducer 控制 PCB v2 —— 元件/焊盘/网表权威数据（单位 mm，原点左下角）。

说明：电气数值仍全部待标定；这里只定义板几何、封装焊盘与连接关系，供
真实 A* 布线（router_v2.py）和 3D/2D 渲染共用。
"""

from __future__ import annotations
from dataclasses import dataclass, field
import math

BOARD_W, BOARD_H = 120.0, 80.0
THICK = 1.6
COPPER_OZ = 1
MOUNT_HOLE_D = 3.2
MOUNT_PITCH_X, MOUNT_PITCH_Y = 112.0, 72.0
MOUNT_X = (BOARD_W - MOUNT_PITCH_X) / 2
MOUNT_Y = (BOARD_H - MOUNT_PITCH_Y) / 2
MOUNTS = [(MOUNT_X, MOUNT_Y), (BOARD_W - MOUNT_X, MOUNT_Y),
          (MOUNT_X, BOARD_H - MOUNT_Y), (BOARD_W - MOUNT_X, BOARD_H - MOUNT_Y)]

ZONES = {
    "A": ("相位源驱动", 10, 45, 45, 27),
    "B": ("参量调制驱动", 65, 45, 47, 27),
    "C": ("PLL/反馈", 10, 20, 45, 22),
    "D": ("读出前端", 65, 20, 47, 22),
    "E": ("整流负载", 10, 5, 45, 12),
    "F": ("电源与安全", 65, 5, 47, 12),
}


@dataclass
class Comp:
    ref: str
    kind: str
    zone: str
    x: float
    y: float
    rot: float = 0.0
    w: float = 0.0
    h: float = 0.0
    bh: float = 1.0
    value: str = "待标定"
    desc: str = ""
    pins: int = 2


@dataclass
class Pad:
    ref: str
    pin: int
    x: float
    y: float
    w: float
    h: float
    shape: str = "rect"     # rect | circle
    layer: str = "top"      # top | tht
    drill: float = 0.0
    mask: bool = True

    @property
    def cy(self):
        return self.y

    @property
    def cx(self):
        return self.x


# kind = 封装类型，w/h = 本体外形包络（与旧版一致，便于对照）
C: list[Comp] = [
    # A 相位源驱动
    Comp("U1", "QFP32", "A", 22, 58, 0, 9, 9, 1.6, "MCU/DDS", "相位源 DDS", 32),
    Comp("U2", "SOIC8", "A", 42, 58, 0, 6, 5, 1.5, "缓冲/驱动", "天线驱动", 8),
    Comp("J1", "SMA", "A", 52, 58, 0, 8, 8, 6.0, "相位源", "→ 天线杆", 2),
    Comp("R1", "0603", "A", 16, 50, 0, 1.6, 0.8, 0.8, "待标定", "驱动限流", 2),
    Comp("C1", "0603", "A", 20, 50, 0, 1.6, 0.8, 0.8, "待标定", "去耦", 2),
    # B 参量调制驱动
    Comp("U3", "QFP32", "B", 76, 58, 0, 9, 9, 1.6, "倍频/调制", "2ω0 合成", 32),
    Comp("U9", "SOIC8", "B", 94, 62, 0, 6, 5, 1.5, "衰减/移相", "h/φ 控制", 8),
    Comp("Q1", "SOT23", "B", 94, 54, 0, 3, 3, 1.2, "功放", "调制驱动", 3),
    Comp("Q2", "SOT23", "B", 100, 54, 0, 3, 3, 1.2, "功放", "调制驱动", 3),
    Comp("J2", "TERM2", "B", 108, 58, 0, 8, 6, 5.0, "调制线圈", "→ 外/内线圈", 2),
    # C PLL/反馈
    Comp("U4", "SOIC8", "C", 22, 30, 0, 6, 5, 1.5, "鉴相器", "PLL", 8),
    Comp("U5", "SOIC8", "C", 38, 30, 0, 6, 5, 1.5, "环路滤波", "反馈", 8),
    Comp("J3", "SMA", "C", 50, 30, 0, 8, 8, 6.0, "相位参考", "外部参考", 2),
    Comp("R2", "0603", "C", 16, 24, 0, 1.6, 0.8, 0.8, "待标定", "滤波", 2),
    # D 读出前端
    Comp("U6", "SOIC8", "D", 76, 30, 0, 6, 5, 1.5, "前置放大", "高阻输入", 8),
    Comp("U7", "SOIC8", "D", 90, 30, 0, 6, 5, 1.5, "带通/IQ", "解调", 8),
    Comp("U8", "QFP32", "D", 103, 27.5, 0, 9, 9, 1.6, "MCU/DFT", "R_ci 计算", 32),
    Comp("J4", "SMA", "D", 108, 41.5, 0, 8, 8, 6.0, "读出环", "→ μ/R_ci 环", 2),
    # E 整流负载
    Comp("D1", "SOD123", "E", 18, 11, 0, 3.5, 2, 1.2, "同步整流", "", 2),
    Comp("D2", "SOD123", "E", 28, 11, 0, 3.5, 2, 1.2, "同步整流", "", 2),
    Comp("R3", "2512", "E", 40, 11, 0, 6, 3, 1.5, "负载", "负载电阻", 2),
    Comp("J5", "TERM2", "E", 50, 11, 0, 8, 6, 5.0, "输出", "→ 负载/端子", 2),
    # F 电源与安全
    Comp("U10", "SOIC8", "F", 76, 11, 0, 6, 5, 1.5, "比较器", "过流/过压", 8),
    Comp("U11", "SOIC8", "F", 90, 11, 0, 6, 5, 1.5, "窗狗", "复位", 8),
    Comp("Q3", "SOT23", "F", 100, 11, 0, 3, 3, 1.2, "开关", "PUMP_ON", 3),
    Comp("J6", "TERM4", "F", 110, 11, 0, 10, 8, 6.0, "泵浦/急停", "→ 外部泵浦", 4),
]

NETS: list[tuple[str, list[tuple[str, int]]]] = [
    ("PHI_REF", [("U1", 14), ("U4", 2)]),
    ("MOD_2W", [("U3", 20), ("U9", 1), ("J2", 1)]),
    ("MOD_PHI", [("U4", 7), ("U9", 2)]),
    ("READ_SIG", [("J4", 1), ("U6", 3)]),
    ("RCI_DATA", [("U8", 12), ("U5", 4)]),
    ("RECT_OUT", [("D1", 2), ("D2", 2), ("R3", 1), ("J5", 1)]),
    ("PUMP_ON", [("U10", 6), ("Q3", 1), ("J6", 1)]),
    ("FAULT", [("U10", 7), ("U11", 5), ("U3", 8), ("Q1", 2), ("Q2", 2), ("Q3", 2)]),
    ("PWR_3V3", [("U1", 8), ("U4", 4), ("U6", 8), ("U8", 8)]),
    ("PWR_ANA", [("U6", 4), ("U7", 4), ("U9", 4)]),
    ("PWR_PWR", [("Q1", 3), ("Q2", 3), ("Q3", 3)]),
    ("GND", [("J6", 2), ("U1", 16), ("U8", 16), ("U10", 4)]),
]

POWER_NETS = {"PWR_3V3", "PWR_ANA", "PWR_PWR", "GND", "RECT_OUT", "PUMP_ON"}


def comp_map():
    return {c.ref: c for c in C}


# ---------------------------------------------------------------- 焊盘工厂
def _qfp32(c: Comp) -> list[Pad]:
    pads = []
    hw, hh = c.w / 2, c.h / 2
    t = [-3.5, -2.5, -1.5, -0.5, 0.5, 1.5, 2.5, 3.5]
    px = hw + 0.75
    py = hh + 0.75
    # 左 1..8 上→下
    for i, yy in enumerate(reversed(t)):
        pads.append(Pad(c.ref, i + 1, c.x - px, c.y + yy, 1.5, 0.5))
    # 下 9..16 左→右
    for i, xx in enumerate(t):
        pads.append(Pad(c.ref, i + 9, c.x + xx, c.y - py, 0.5, 1.5))
    # 右 17..24 下→上
    for i, yy in enumerate(t):
        pads.append(Pad(c.ref, i + 17, c.x + px, c.y + yy, 1.5, 0.5))
    # 上 25..32 右→左
    for i, xx in enumerate(reversed(t)):
        pads.append(Pad(c.ref, i + 25, c.x + xx, c.y + py, 0.5, 1.5))
    return pads


def _soic8(c: Comp) -> list[Pad]:
    pads = []
    ys = [2.25, 0.75, -0.75, -2.25]
    px = c.w / 2 + 0.75
    for i, yy in enumerate(ys):
        pads.append(Pad(c.ref, i + 1, c.x - px, c.y + yy, 1.3, 0.6))
    for i, yy in enumerate(reversed(ys)):
        pads.append(Pad(c.ref, i + 5, c.x + px, c.y + yy, 1.3, 0.6))
    return pads


def _sot23(c: Comp) -> list[Pad]:
    return [
        Pad(c.ref, 1, c.x - 1.9, c.y + 0.95, 1.0, 0.6),
        Pad(c.ref, 2, c.x - 1.9, c.y - 0.95, 1.0, 0.6),
        Pad(c.ref, 3, c.x + 1.9, c.y, 1.0, 0.6),
    ]


def _sma(c: Comp) -> list[Pad]:
    pads = [Pad(c.ref, 1, c.x, c.y, 2.0, 2.0, shape="circle")]
    for dx in (-2.8, 2.8):
        for dy in (-2.8, 2.8):
            pads.append(Pad(c.ref, 2, c.x + dx, c.y + dy, 1.2, 1.2, shape="circle"))
    return pads


def _two(c: Comp, dx: float = 0.9, w: float = 0.8, h: float = 0.95):
    return [Pad(c.ref, 1, c.x - dx, c.y, w, h),
            Pad(c.ref, 2, c.x + dx, c.y, w, h)]


def _term2(c: Comp):
    return [Pad(c.ref, 1, c.x - 2.0, c.y, 2.2, 2.2, shape="circle", layer="tht", drill=1.2),
            Pad(c.ref, 2, c.x + 2.0, c.y, 2.2, 2.2, shape="circle", layer="tht", drill=1.2)]


def _term4(c: Comp):
    xs = [-3.75, -1.25, 1.25, 3.75]
    return [Pad(c.ref, i + 1, c.x + xx, c.y, 2.0, 2.4, shape="circle", layer="tht", drill=1.2)
            for i, xx in enumerate(xs)]


def pads_of(c: Comp) -> list[Pad]:
    k = c.kind
    if k == "QFP32":
        return _qfp32(c)
    if k == "SOIC8":
        return _soic8(c)
    if k == "SOT23":
        return _sot23(c)
    if k == "SMA":
        return _sma(c)
    if k == "TERM2":
        return _term2(c)
    if k == "TERM4":
        return _term4(c)
    if k == "0603":
        return _two(c, 0.9, 0.8, 0.95)
    if k == "SOD123":
        return _two(c, 1.9, 1.1, 1.4)
    if k == "2512":
        return _two(c, 2.95, 1.4, 3.4)
    raise ValueError(k)


def all_pads() -> list[Pad]:
    out = []
    for c in C:
        out.extend(pads_of(c))
    return out


if __name__ == "__main__":
    ps = all_pads()
    print("comps", len(C), "pads", len(ps), "nets", len(NETS))
    by = {}
    for p in ps:
        by[(p.ref, p.pin)] = p
    missing = []
    for n, terms in NETS:
        for ref, pin in terms:
            if (ref, pin) not in by:
                missing.append((n, ref, pin))
    print("missing pins:", missing)
