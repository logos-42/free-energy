"""生成球形换能器标注原理图（服务器端 PIL，中文字体）。"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
src = Image.open(ROOT / "assets" / "sphere_cutaway.png").convert("RGB")
W, H = 1700, 1900
canvas = Image.new("RGB", (W, H), (249, 250, 252))
canvas.paste(src.resize((1360, 1360)), (170, 90))
d = ImageDraw.Draw(canvas)
FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def F(s):
    return ImageFont.truetype(FP, s)


ft, fs, fl, fn = F(38), F(19), F(21), F(17)
d.text((60, 30), "相位参量共振换能器 — 球形腔原理示意（R=100 mm）", font=ft, fill=(22, 26, 32))
d.text((60, 70), "相位源 → 高 Q 谐振器 → 2ω0 参量调制 → μ/R_ci 读出 → 锁相反馈 → 整流负载 → 能量账本",
       font=fs, fill=(80, 88, 98))

marks = [
    (908, 488, "4"),   # 读出环
    (1025, 595, "3"),  # 2ω0 调制绕组
    (879, 726, "2"),   # 谐振环
    (850, 955, "5"),   # 相位源
    (578, 556, "1"),   # 球壳
    (588, 1285, "6"),  # 控制 PCB
]
for x, y, n in marks:
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(30, 90, 180), outline=(255, 255, 255), width=2)
    d.text((x - 5, y - 11), n, font=F(17), fill=(255, 255, 255))

legend = [
    ("1 球壳 R=100 mm", "壁厚 3.5 mm 铜壳；赤道法兰螺栓 + 顶部玻璃观察窗 + 3 径向端口"),
    ("2 高 Q 谐振环", "Ø100 黄铜环 + 相位波螺旋；表面损耗模型 Q≈18,500"),
    ("3 2ω0 调制绕组", "内外两组环形骨架 + 铜线螺旋（上下对称），调制深度 h 可调"),
    ("4 μ/R_ci 读出环", "PCB 环 + 8 SMD + 4 金探针；R_ci>3σ 判据"),
    ("5 相位源陶瓷栈", "中心轴陶瓷绝缘栈 + 金发射球，底部穿墙引入"),
    ("6 控制 PCB", "A–F 六区；12 网全通 / 24 过孔 / 真实 A* 布线"),
]
for i, (h, b) in enumerate(legend):
    cx = 80 if i < 3 else 880
    cy = 1490 + (i % 3) * 58
    d.text((cx, cy), h, font=fl, fill=(24, 30, 38))
    d.text((cx + 200, cy + 1), b, font=fn, fill=(90, 98, 108))

d.line((60, 1470, W - 60, 1470), fill=(200, 206, 214), width=1)
d.text((60, 1782), "估算（示意，未标定）：f≈1.31 GHz；Q≈18,500；h_th=2/Q≈1.08e-4；球/立方体 Q 比≈1.24（同体积、表面损耗模型）。",
       font=fn, fill=(90, 98, 108))
d.text((60, 1818), "边界：W_out ≤ W_pump + ΔU_nonEq（平衡态 ≤ 泵浦；零泵浦 ≤ 0）；球形几何不改变能量账本，不是已验证能量机器。",
       font=fn, fill=(150, 70, 60))

out = ROOT / "assets" / "sphere_principle_annotated.png"
canvas.save(out)
print("WROTE", out, out.stat().st_size)
