# Phase Transducer 相位参量共振换能器 — 制造与装配说明

> **边界先行**：这是**原理验证装置**图纸，不是已验证的能量机器。图纸中的尺寸/材质/公差全部来自 `transducer.sculta` 的解析几何与工程常规取值，**不是实测标定结果**。\(h>2/Q\)、\(R_{ci}>3\sigma\)、\(\theta\to\mu\) 耦合都还没有实验数据支撑；平衡态真空零点能不能持续净取能。本装置只用于检验「非平衡相位自由能在高 Q 谐振 + 参量调制下能否被读出与整流」这一判决问题。

## 1. 图纸包清单

| 文件 | 用途 |
|---|---|
| `Phase Transducer-GA.svg` / `.png` | 总装图：主视/右视/俯视、尺寸链、公差、BOM 序号球 |
| `Phase Transducer-PARTS.svg` / `.png` | 零件图：7 个关键零件的尺寸与材质 |
| `dimensions.csv` | 零件尺寸表（与图纸同源） |
| `assembly/bom.csv` | BOM 物料表（22 项） |
| `transducer.sculta` |  assembled 状态参数化模型（33 部件） |
| `transducer.glb` | assembled 3D 模型 |
| `transducer_exploded.sculta` / `.glb` | 爆炸视图（装配层次） |
| `transducer_exploded_blueprint.svg` | 爆炸视图三视图 |
| `preview_*.png` | 等轴测/俯视/正视/爆炸预览 |
| `principle_annotated.png` | 原理链路标注图 |

## 2. 装配基准与顺序

- **基准 A**：底座圆盘上表面（Z=8 mm）；**基准 B**：四个支脚底面（Z=−12 mm）。总高 233 mm 以 B 为零点。
- 所有同心件（谐振环、内外调制线圈、读出环、相位源环）同轴度 ≤0.30 mm，以 Z 轴为公共轴；装配时先用相位源天线杆定轴，再逐层套入。
- 建议顺序（对应爆炸图自下而上）：
  1. 底座圆盘 + 装饰环 + 四支脚（基准 A/B 一次装夹加工保证同轴）；
  2. 锁相反馈板与整流负载板分别置于 ±Y 侧，Z≈24 mm；
  3. 调制外/内线圈与六个绕组块置于 Z=78–102 mm；
  4. 谐振支柱 → 轮毂 → 四辐条 → 高 Q 谐振环，环心 Z=90 mm；
  5. μ/R_ci 读出环与四探针置于 Z=113–119 mm；
  6. 防护罩筒与顶盖（半透明 PC），顶盖压边环锁紧；
  7. 相位源天线杆、注入环、端点球穿出顶盖中心孔 Ø16。

## 3. 关键工艺

- 高 Q 谐振环（PhaseTransducer-13）：黄铜 H62 抛光至 Ra 0.8，Q 值与固有频率 \(\omega_0\) **待实测**；图纸尺寸不构成 Q 值保证。
- 调制线圈（PhaseTransducer-14/15/16）：匝数、线径、骨架材料、驱动电压/电流均未标定，图中外径 176/84 mm 为几何包络，不是电气设计。
- 读出环（PhaseTransducer-17）：PCB 环形天线；判据 \(R_{ci}=\omega_{ci}^{\rm on}/\omega_{ci}^{\rm off}-1>3\sigma\) 需开/关对照 + 盲测。
- 一般机加工公差 ±0.20 mm；塑料件 ±0.50 mm；未注倒角 C0.5。
- 接线见 3D 模型彩色引线：橙=相位源，棕=调制，绿=读出，黄=负载。

## 4. 测试判定（预写）

- 若 \(R_{ci}>3\sigma\)：进入标定，测 \(\mu(B)/\mu(f)/\mu(\text{配比})\) 与 \(Q\)，此处只是第一格阶梯。
- 若 \(R_{ci}\approx0\)（δ 精度内）：按既有 D1 口径判 H1 证伪并停装置线，不追加投入。
- 无论哪一分支，都**不能**由此图推出「已造出零点能机器」；能量账本必须闭合到外部泵浦/非平衡自由能。

## 5. 复现命令

```bash
cd /Users/apple/Downloads/lean/ProjectionPhysics/artifacts/phase_parametric_transducer
python3 src/make_drawings.py
python3 src/make_bom.py
node ../../../node_modules/sculta-3d/bin/sculta.mjs eval --scene \
  --out transducer.glb --render preview_iso.png --view iso --size 1000 transducer.sculta
node ../../../node_modules/sculta-3d/bin/sculta.mjs eval --scene \
  --out transducer_exploded.glb --render preview_exploded.png \
  --draw transducer_exploded_blueprint.svg --view iso --size 1100 transducer_exploded.sculta
```
