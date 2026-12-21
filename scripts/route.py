#!/usr/bin/env python3
"""Phase Transducer 控制 PCB v2 —— 真实双层栅格 A* 布线器。

输入：board_v2.C 元件焊盘 + NETS 网表
输出：PCB/route.json（线段、过孔、统计）与打印连通/失败信息

几何约定：栅格 step=0.25 mm；层 0=top，1=bottom；允许 8 邻域与 45° 斜线。
避让：焊盘/走线金属外扩 k 格写禁入图（不同网络不可进入，本网络可通行）。
真实数值全部属于几何布线占位；不声称通过厂家 DRC/阻抗/载流签核。
"""

from __future__ import annotations
import heapq
import json
import math
import pathlib
import sys
import time

import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve()
SRC = HERE.parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(SRC))
import board_v2 as B  # noqa: E402

STEP = 0.25
CLEAR = float(__import__("os").environ.get("PPT_CLEAR", "0.20"))
NX = int(round(B.BOARD_W / STEP)) + 1
NY = int(round(B.BOARD_H / STEP)) + 1
N = NX * NY
VIA_COST = 9.0
W_SIG = 0.30
W_PWR = 0.50

NC = -2
FREE = -1


def cell_xy(ix: int, iy: int):
    return round(ix * STEP, 4), round(iy * STEP, 4)


def cells_rect(cx, cy, w, h, circle=False):
    """返回格心落入焊盘几何的 (iy, ix) 列表。"""
    if circle:
        r = w / 2.0
        rng = int(math.ceil(r / STEP)) + 1
        x0 = int(round(cx / STEP)); y0 = int(round(cy / STEP))
        out = []
        for dy in range(-rng, rng + 1):
            for dx in range(-rng, rng + 1):
                if (dx * STEP) ** 2 + (dy * STEP) ** 2 <= r * r + 1e-9:
                    iy, ix = y0 + dy, x0 + dx
                    if 0 <= iy < NY and 0 <= ix < NX:
                        out.append((iy, ix))
        return out
    ix0 = max(0, int(math.floor((cx - w / 2) / STEP + 1e-9)))
    ix1 = min(NX - 1, int(math.floor((cx + w / 2) / STEP + 1e-9)))
    iy0 = max(0, int(math.floor((cy - h / 2) / STEP + 1e-9)))
    iy1 = min(NY - 1, int(math.floor((cy + h / 2) / STEP + 1e-9)))
    return [(iy, ix) for iy in range(iy0, iy1 + 1) for ix in range(ix0, ix1 + 1)]


def disk_mask(r: int) -> np.ndarray:
    rr = np.arange(-r, r + 1)
    dy, dx = np.meshgrid(rr, rr, indexing="ij")
    return (dx * dx + dy * dy) <= r * r


def dilate_set(mask: np.ndarray, r: int) -> np.ndarray:
    return ndimage.binary_dilation(mask, structure=disk_mask(r)) if r > 0 else mask


def main():
    t0 = time.time()
    comps = B.comp_map()
    allp = B.all_pads()
    pad_by_refpin = {(p.ref, p.pin): p for p in allp}
    net_names = [n for n, _ in B.NETS]
    nid_of = {n: i + 1 for i, n in enumerate(net_names)}
    net_terms = {n: terms for n, terms in B.NETS}

    # ---------- 1. 焊盘实际铜 + 所属网络
    pad_owner = np.full((2, NY, NX), FREE, dtype=np.int32)
    pad_cells = {}   # (ref,pin) -> list[(layer, iy, ix)]
    for c in B.C:
        for p in B.pads_of(c):
            net = None
            for n, terms in B.NETS:
                if (c.ref, p.pin) in terms:
                    net = n
                    break
            val = nid_of[net] if net else NC
            layers = [0, 1] if p.layer == "tht" else [0]
            cells = cells_rect(p.x, p.y, p.w, p.h, p.shape == "circle")
            pad_cells[(c.ref, p.pin)] = [(L, iy, ix) for L in layers for iy, ix in cells]
            for L, iy, ix in pad_cells[(c.ref, p.pin)]:
                old = int(pad_owner[L, iy, ix])
                if old not in (FREE, val):
                    print(f"WARN pad overlap {c.ref}.{p.pin} net={net} vs id={old} at {ix*STEP},{iy*STEP}")
                pad_owner[L, iy, ix] = val

    # ---------- 2. 禁入图：pad actual + halo；body keepout；edge/mount
    block = pad_owner.copy()
    # NC 焊盘先扩散
    for L in range(2):
        m = (pad_owner[L] == NC)
        if m.any():
            dm = dilate_set(m, 2)
            sel = dm & (block[L] == FREE)
            block[L][sel] = NC
    for nid in range(1, len(net_names) + 1):
        for L in range(2):
            m = (pad_owner[L] == nid)
            if m.any():
                dm = dilate_set(m, 2)
                sel = dm & (block[L] == FREE)
                block[L][sel] = nid

    # component body keepout on top (only free cells；pads保留)
    for c in B.C:
        cells = cells_rect(c.x, c.y, c.w + 0.3, c.h + 0.3)
        for iy, ix in cells:
            if block[0, iy, ix] == FREE:
                block[0, iy, ix] = NC

    # board edge keepout 0.6mm
    edge = int(math.ceil(0.6 / STEP))
    block[:, :edge, :] = NC
    block[:, NY - edge:, :] = NC
    block[:, :, :edge] = NC
    block[:, :, NX - edge:] = NC
    # mounting holes keepout
    for hx, hy in B.MOUNTS:
        for iy, ix in cells_rect(hx, hy, 2 * (B.MOUNT_HOLE_D / 2 + 0.55),
                                 2 * (B.MOUNT_HOLE_D / 2 + 0.55), circle=True):
            block[:, iy, ix] = NC

    # ---------- 3. 工具
    def width_of(net):
        return W_PWR if net in B.POWER_NETS else W_SIG

    def halo_r(net):
        w = width_of(net)
        return int(math.ceil((w / 2 + CLEAR + 0.08) / STEP))

    def paint_halo(mask_new: np.ndarray, L: int, nid: int, k: int):
        if not mask_new.any():
            return
        dm = dilate_set(mask_new, k)
        sel = dm & (block[L] == FREE)
        block[L][sel] = nid

    evaluations = [0]

    def astar(nid, tree_states, target_states, hx, hy):
        """multi-source A*，返回状态列表（start→goal）或 None。"""
        bl = [block[0].ravel().tolist(), block[1].ravel().tolist()]
        g = [float("inf")] * (2 * N)
        par = [-1] * (2 * N)
        heap = []
        for s in tree_states:
            if g[s] > 0.0:
                g[s] = 0.0
                L = s // N
                rem = s - L * N
                iy, ix = divmod(rem, NX)
                # 仅在可通行格起步（target pad actual 是 own nid 可通行）
                if bl[L][rem] in (FREE, nid):
                    h = math.hypot(iy - hy, ix - hx)
                    heapq.heappush(heap, (h, s))
        if not heap:
            return None
        # 允许在目标 pad 任意实际格结束
        goal = target_states
        # 目标层集合
        by_layer_goal = {0: set(), 1: set()}
        for s in goal:
            L = s // N
            by_layer_goal[L].add(s - L * N)
        dirs = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                (1, 1, 1.41421356), (1, -1, 1.41421356),
                (-1, 1, 1.41421356), (-1, -1, 1.41421356)]
        while heap:
            f, s = heapq.heappop(heap)
            L = s // N
            rem = s - L * N
            iy, ix = divmod(rem, NX)
            curg = g[s]
            if rem in by_layer_goal[L]:
                # reconstruct
                path = []
                cur = s
                while cur != -1:
                    path.append(cur)
                    cur = par[cur]
                path.reverse()
                return path
            blL = bl[L]
            for dy, dx, cost in dirs:
                ny, nx = iy + dy, ix + dx
                if ny < 0 or ny >= NY or nx < 0 or nx >= NX:
                    continue
                nrem = ny * NX + nx
                if blL[nrem] != FREE and blL[nrem] != nid:
                    continue
                if dx and dy:
                    if blL[iy * NX + nx] not in (FREE, nid) or blL[ny * NX + ix] not in (FREE, nid):
                        continue
                ns = L * N + nrem
                ng = curg + cost
                if ng + 1e-12 < g[ns]:
                    g[ns] = ng
                    par[ns] = s
                    h = math.hypot(ny - hy, nx - hx)
                    heapq.heappush(heap, (ng + h, ns))
            # layer switch via
            oL = 1 - L
            if bl[oL][rem] in (FREE, nid):
                ns = oL * N + rem
                ng = curg + VIA_COST
                if ng + 1e-12 < g[ns]:
                    g[ns] = ng
                    par[ns] = s
                    h = math.hypot(iy - hy, ix - hx)
                    heapq.heappush(heap, (ng + h, ns))
            evaluations[0] += 1
        return None

    def simplify(points):
        if len(points) <= 2:
            return points
        out = [points[0]]
        for i in range(1, len(points) - 1):
            x0, y0 = out[-1]
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) > 1e-9:
                out.append(points[i])
        out.append(points[-1])
        return out

    segments = []
    vias = []
    failures = []

    # 排序：宽网/多端先布
    order = sorted(net_names, key=lambda n: (-(1 if n in B.POWER_NETS else 0),
                                               -len(net_terms[n]), n))
    for net in order:
        nid = nid_of[net]
        terms = net_terms[net]
        w = width_of(net)
        k = halo_r(net)
        # 每个 terminal 的 pad 实际格
        pad_state_list = []
        for ref, pin in terms:
            p = pad_by_refpin[(ref, pin)]
            cs = pad_cells[(ref, pin)]
            pad_state_list.append((p, cs))
        # 树初始=第一个 pad actual 状态
        tree = set()
        for L, iy, ix in pad_state_list[0][1]:
            s = L * N + iy * NX + ix
            tree.add(s)
        # 已连接 pad 实际格（用于填充）
        connected_idx = 0
        remaining = list(range(1, len(pad_state_list)))
        while remaining:
            # 选距离当前树最近的剩余 pad
            def dist_to_tree(cs):
                best = 1e9
                for L, iy, ix in cs:
                    for s in list(tree)[:1]:  # coarse use bbox of tree
                        pass
                # 用 tree 的当前坐标包围盒中心近似
                txs = [(s % N) % NX for s in tree]
                tys = [((s % N) // NX) for s in tree]
                if not txs:
                    return 0
                cx = sum(txs) / len(txs); cy = sum(tys) / len(tys)
                return math.hypot(iy - cy, ix - cx)
            remaining.sort(key=lambda j: dist_to_tree(pad_state_list[j][1]))
            j = remaining.pop(0)
            p, cs = pad_state_list[j]
            target_states = set()
            # 目标 top 层；THT 允许 bottom 也可达（cs 已按层列出）
            for L, iy, ix in cs:
                target_states.add(L * N + iy * NX + ix)
            # A* 目标中心近似
            ty = int(round(p.y / STEP)); tx = int(round(p.x / STEP))
            t1 = time.time()
            path = astar(nid, tree, target_states, tx, ty)
            if path is None:
                failures.append({"net": net, "to": f"{p.ref}.{p.pin}",
                                 "reason": "no route"})
                print(f"FAIL {net} -> {p.ref}.{p.pin}")
                continue
            # 拆状态：层切换→via；同层→polyline
            runs = []       # [(layer, [(iy,ix)...])]
            vias_new = []
            for kk, s in enumerate(path):
                L = s // N
                rem = s - L * N
                iy, ix = divmod(rem, NX)
                if kk > 0:
                    Lp = path[kk - 1] // N
                    if L != Lp:
                        vias_new.append((ix, iy))
                        continue
                if not runs or runs[-1][0] != L:
                    runs.append([L, []])
                runs[-1][1].append((iy, ix))
            # 添加实际铜 cell 到 block & tree
            add_mask = [np.zeros((NY, NX), dtype=bool), np.zeros((NY, NX), dtype=bool)]
            for L, pts in runs:
                for iy, ix in pts:
                    s = L * N + iy * NX + ix
                    tree.add(s)
                    block[L, iy, ix] = nid
                    add_mask[L][iy, ix] = True
                    if not pad_owner[L, iy, ix] == nid:
                        # 只对非焊盘铜做记录
                        pass
            # 目标 pad 实际格加入树
            for L, iy, ix in cs:
                tree.add(L * N + iy * NX + ix)
            # via cell 增铜并记录
            for ix, iy in vias_new:
                for L in (0, 1):
                    block[L, iy, ix] = nid
                    add_mask[L][iy, ix] = True
                vias.append({"net": net, "x": round(ix * STEP, 3), "y": round(iy * STEP, 3),
                             "d": 0.40, "drill": 0.20})
            # 生成线段
            for L, pts in runs:
                simp = simplify([(round(ix * STEP, 3), round(iy * STEP, 3)) for iy, ix in pts])
                for a, b in zip(simp, simp[1:]):
                    if a != b:
                        segments.append({"net": net, "layer": "top" if L == 0 else "bottom",
                                         "width": w, "x1": a[0], "y1": a[1],
                                         "x2": b[0], "y2": b[1]})
            # 外围 halo
            for L in (0, 1):
                paint_halo(add_mask[L], L, nid, k)
            dt = time.time() - t1
            print(f"ROUTE {net:9s} -> {p.ref}.{p.pin} len={len(path)} segs={len(segments)} t={dt:.2f}s")
        # 未用引脚（同一封装里的其它 pad）的 halo 已画；无额外动作

    # ---------- 4. 输出
    out = {
        "board": {"w": B.BOARD_W, "h": B.BOARD_H, "thick": B.THICK,
                  "step": STEP, "clear": CLEAR, "layers": 2},
        "nets": [{"name": n, "width": width_of(n), "pins": [f"{r}.{p}" for r, p in t]}
                 for n, t in B.NETS],
        "segments": segments,
        "vias": vias,
        "failures": failures,
        "stats": {"components": len(B.C), "pads": len(allp),
                  "nets": len(net_names), "segments": len(segments),
                  "vias": len(vias), "failed": len(failures),
                  "eval_pops": evaluations[0], "seconds": round(time.time() - t0, 2)},
    }
    dest = ROOT / "route.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    # 俯视 copper 掩码 npy 便于渲染
    np.save(ROOT / "owner_top.npy", block[0])
    np.save(ROOT / "owner_bottom.npy", block[1])
    print("WROTE", dest, out["stats"])
    if failures:
        print("FAILURES:", failures)


if __name__ == "__main__":
    main()
