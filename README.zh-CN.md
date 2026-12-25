# 相位参量共振换能器

[English](README.md) | 中文

一台桌面级原理验证装置，用于检验外部注入的非平衡相位自由能能否在高 Q 谐振器的参量阈值附近被放大、经质量取消通道读出，并整流为可审计的输出。

> **范围与诚实边界**：本仓库包含设计、3D 模型、布线数据、渲染脚本、物理原理、装配工艺与 Lean 形式化证明。它是**原理验证**产物，**不是已验证的能量机器**。所有电气数值（$Q,\omega_0,h,\gamma,\mu$、耦合、增益、阈值）**均未标定**。平衡态真空零点能不能被持续净取出；本装置只计量外部泵浦或非平衡相位自由能。

## 物理链路一句话

相位源注入 $\theta$ 并驱动 $F_\theta$ 进入高 $Q$ 谐振器；调制线圈施加 $2\omega_0$ 参量驱动（深度 $h$、相位 $\phi$），锁相反馈把回路维持在阈值附近。当参量增益超过阻尼，谐振器包络增长；PCB 环形读出天线与四探针测量回旋频移 $R_{ci}$，它是质量取消变量 $\mu$ 的可观测量；整流负载与控制状态机把输出对照泵浦与非平衡能量账本计量。更详细的原理、装配与球形几何见 `PRINCIPLE.md`、`ASSEMBLY.md`、`SPHERE.md`。

## 数学推导

### 1. 受驱阻尼参量振子

核心动力学是刚度被两倍固有频率调制的谐振子：

$$
\ddot x + 2\gamma\dot x + \omega_0^2\bigl[1+h\cos(2\omega_0 t+\phi)\bigr]x = \frac{F_\theta}{m_{\rm eff}},
$$

其中 $\gamma$ 为阻尼率，$\omega_0$ 为固有角频率，$h$ 为调制深度，$\phi$ 为调制相位，$F_\theta$ 为相位源驱动力。

### 2. 慢包络约化（旋转波近似）

把振动写成载波 $e^{-i\omega_0 t}$ 上缓慢变化的复振幅 $A(t)$：

$$
x(t) = \operatorname{Re}\!\left[A(t)e^{-i\omega_0 t}\right],\qquad |\dot A|\ll \omega_0|A|.
$$

于是

$$
\dot x = \operatorname{Re}\!\left[(\dot A-i\omega_0 A)e^{-i\omega_0 t}\right],\qquad
\ddot x = \operatorname{Re}\!\left[(\ddot A-2i\omega_0\dot A-\omega_0^2 A)e^{-i\omega_0 t}\right].
$$

丢弃二阶慢项 $\ddot A$（慢包络假设），代入运动方程得

$$
\ddot x+2\gamma\dot x+\omega_0^2 x
= \operatorname{Re}\!\left[(-2i\omega_0\dot A-2i\gamma\omega_0 A)e^{-i\omega_0 t}\right].
$$

对参量项展开 $\cos(2\omega_0 t+\phi)=\tfrac12(e^{i(2\omega_0t+\phi)}+e^{-i(2\omega_0t+\phi)})$ 与 $x=\tfrac12(Ae^{-i\omega_0t}+A^*e^{i\omega_0t})$：四个乘积中有两个以 $3\omega_0$ 快速振荡，唯一共振项把**共轭**振幅 $A^*$ 折回 $e^{-i\omega_0 t}$ 上：

$$
\omega_0^2h\cos(2\omega_0 t+\phi)\,x
\;\supset\;
\operatorname{Re}\!\left[\frac{\omega_0^2 h}{2}e^{-i\phi}A^* e^{-i\omega_0 t}\right].
$$

比较 $e^{-i\omega_0 t}$ 的复振幅（令 $F_\theta/m_{\rm eff}=\operatorname{Re}[f_\theta e^{-i\omega_0t}]$）：

$$
-2i\omega_0\dot A - 2i\gamma\omega_0 A + \frac{\omega_0^2 h}{2}e^{-i\phi}A^* = f_\theta ,
$$

两边除以 $-2i\omega_0$：

$$
\dot A = -\gamma A + \frac{i h\omega_0}{4}e^{-i\phi}A^* + f_\theta',
\qquad f_\theta'=\frac{i f_\theta}{2\omega_0}.
$$

调制相位 $\phi$ 只旋转正交基，不妨取 $\phi=0$，并写 $A=u+iv$。由 $iA^*=v+iu$ 分离为两个实线性方程：

$$
\begin{pmatrix}\dot u\\ \dot v\end{pmatrix}
=
\underbrace{\begin{pmatrix}
-\gamma & h\omega_0/4\\
h\omega_0/4 & -\gamma
\end{pmatrix}}_{\text{envelopeStep}}
\begin{pmatrix}u\\ v\end{pmatrix}
+
\begin{pmatrix}f_u\\ f_v\end{pmatrix}.
$$

加性驱动 $f_\theta'$ 只改变稳态幅度，并**不**改变决定齐次包络是否增长的特征值。

### 3. 特征模与参量阈值

两个特征向量 $(1,1)$ 与 $(1,-1)$ 给出

$$
\lambda_+ = \frac{h\omega_0}{4}-\gamma,
\qquad
\lambda_- = -\Bigl(\gamma+\frac{h\omega_0}{4}\Bigr).
$$

当 $\gamma,h,\omega_0>0$ 时 $\lambda_-<0$，该模恒衰减。同相包络增长要求 $\lambda_+>0$：

$$
\frac{h\omega_0}{4}>\gamma
\quad\Longleftrightarrow\quad
h>\frac{4\gamma}{\omega_0}.
$$

定义品质因子 $Q=\omega_0/(2\gamma)$，即 $4\gamma/\omega_0=2/Q$，阈值化为

$$
\boxed{\,h>\frac{4\gamma}{\omega_0}=\frac{2}{Q}\,},\qquad
\lambda_+=0\ \text{当}\ h=\frac{4\gamma}{\omega_0}.
$$

未达阈值时 $\lambda_+\le0$ 只给出增长率上界，**不能**反推本体假说被证伪。**边界**：这是慢包络 RWA 线性系统的严格代数结论，不是原二阶 ODE 的完整 Floquet/Mathieu 稳定性证明。

### 4. 读出与 $3\sigma$ 判决线

有效惯性质量由质量取消变量 $\mu$ 参数化：

$$
m_{\rm eff}=s(1-\mu),
$$

其中 $\mu<1$ 保证有效质量为正。对回旋型模 $\omega_{ci}\propto 1/m_{\rm eff}$，打开相位驱动后的频率比为

$$
\frac{\omega_{ci}^{\rm on}}{\omega_{ci}^{\rm off}}
= \frac{m_{\rm eff}^{\rm off}}{m_{\rm eff}^{\rm on}}
= \frac{s}{s(1-\mu)}
= \frac{1}{1-\mu},
$$

因此读出可观测量为

$$
\boxed{\,R_{ci}=\frac{\omega_{ci}^{\rm on}}{\omega_{ci}^{\rm off}}-1
=\frac{1}{1-\mu}-1=\frac{\mu}{1-\mu}\,}.
$$

由于 $\mathrm{d}R_{ci}/\mathrm{d}\mu=1/(1-\mu)^2>0$，$R_{ci}$ 在 $\mu<1$ 上严格递增。代入 $3\sigma$ 判决线并解出 $\mu$（分母 $1-\mu>0$）：

$$
R_{ci}>3\sigma
\iff \frac{\mu}{1-\mu}>3\sigma
\iff \mu>3\sigma(1-\mu)
\iff \boxed{\,\mu>\mu_{\min}=\frac{3\sigma}{1+3\sigma}\,},
$$

当 $\sigma>0$ 时 $\mu_{\min}\in(0,1)$。纯相位平移不改变 $\mu$，因此也不改变 $R_{ci}$。定义开/关差分 $\Delta R_{ci}=R_{ci}(\mu_{\rm on})-R_{ci}(\mu_{\rm off})$：

$$
\text{台架通过}\iff \Delta R_{ci}\ne0,
\qquad
\Delta R_{ci}>0\iff \mu_{\rm off}<\mu_{\rm on}<1.
$$

若 $R_{ci}\approx0$ 且落在分辨率 $\delta$ 内，则按判据停装置线，不继续追加投入。

### 5. 能量账本

一个实验周期内，含损耗与非平衡自由能项的热力学第一定律给出

$$
\boxed{\,W_{\rm out}\le W_{\rm pump}+\Delta U_{\rm nonEq}\,}.
$$

直接推论：

- 平衡态（$\Delta U_{\rm nonEq}=0$）：$W_{\rm out}\le W_{\rm pump}$；
- 零泵浦平衡态：$W_{\rm out}\le0$；
- 严格净增益 $W_{\rm out}>W_{\rm pump}$ 要求 $\Delta U_{\rm nonEq}>0$。

对 $n$ 个周期求和：

$$
\sum_{i=1}^{n}W_{{\rm out},i}
\le
\sum_{i=1}^{n}W_{{\rm pump},i}
+
\sum_{i=1}^{n}\Delta U_{{\rm nonEq},i}.
$$

若每期 $\Delta U_i\le0$，累计输出不可能超过累计泵浦；任何累计正净增益必然要求至少一期 $\Delta U_i>0$。**结论**：平衡态真空零点能不能持续净取能；本装置只转换外部泵浦或非平衡相位自由能。

### 6. 从阈值到读出的桥接不是定理

"越过参量阈值就必然出现 $R_{ci}$ 响应"在代数上**不成立**。取参数点

$$
(h,\gamma,\omega_0,r,\sigma)=(1,0,1,0,1)
$$

它满足 $h>4\gamma/\omega_0=0$，但 $r\not>3\sigma=3$。因此耦合 $\theta\to\mu$ 必须作为**显式物理桥接假设**写进实验判据；它既不能由阈值定义推出，也不能由未达阈值反推证伪。

### 7. 球腔几何、品质因子与阈值估算

对半径 $R=0.10\ \mathrm{m}$、壁厚 3.5 mm 的铜球壳，最低腔模根 $ka\approx2.7437$，给出

$$
f\approx\frac{2.7437}{2\pi}\frac{c}{R}\approx0.437\frac{c}{R}\approx1.309\ \mathrm{GHz},
\quad \omega=8.225\times10^9\ \mathrm{rad/s}.
$$

模体积、表面积与几何比为

$$
V=\frac43\pi R^3=4.189\ \mathrm{L},\qquad
A=4\pi R^2=1256.6\ \mathrm{cm^2},\qquad
\frac{V}{A}=\frac{R}{3}=0.0333\ \mathrm{m},\quad \frac{A}{V}=30.0\ \mathrm{m^{-1}}.
$$

铜电导率 $\sigma_{\rm Cu}=5.96\times10^7\ \mathrm{S/m}$，表面电阻为

$$
R_s=\sqrt{\frac{\omega\mu_0}{2\sigma_{\rm Cu}}}\approx9.31\ \mathrm{m\Omega}.
$$

在理想金属、表面损耗主导模型下（模形因子 1，忽略介质/辐射/开孔/接头损耗），品质因子正比于 $V/A$：

$$
Q\approx\frac{\omega\mu_0}{2R_s}\frac{V}{A}\approx18{,}500,
\qquad
h_{\rm th}=\frac{2}{Q}\approx1.08\times10^{-4}.
$$

同体积 $V=4.189\ \mathrm{L}$ 下，立方体边长 $s=(3V/4\pi)^{1/3}=16.12\ \mathrm{cm}$、$A=6s^2=1559.1\ \mathrm{cm^2}$（$A/V=37.2\ \mathrm{m^{-1}}$，$Q\approx14{,}900$）；圆柱 $r=8.74\ \mathrm{cm}, h=17.47\ \mathrm{cm}$ 的 $A=1438.5\ \mathrm{cm^2}$（$A/V=34.3\ \mathrm{m^{-1}}$，$Q\approx16{,}200$）。于是球相对立方体 $Q_{\rm sphere}/Q_{\rm cube}\approx1.24$（+24%）、相对圆柱 $\approx1.145$（+14.5%），阈值 $h_{\rm th}$ 分别降低约 19% 与 13%。这是几何上界估计，不是实测增益。

临界耦合 $Q_c=Q/2$、输入 $P_{\rm in}=1\ \mathrm{W}$ 时，环流功率 $P_{\rm circ}=2P_{\rm in}$，储能为

$$
U=\frac{P_{\rm circ}}{\omega}=\frac{2}{\omega}\approx2.43\times10^{-10}\ \mathrm{J},
\qquad
H\approx\sqrt{\frac{2U}{\mu_0 V}}\approx0.30\ \mathrm{A/m}.
$$

理想情况下输出 1 J 仍需约 1 J 泵浦能量。固定外部耦合 $Q_c=1000$ 时，提取比 $\eta_c=Q_c/Q$ 为球 5.4%、立方体 6.7%：$Q$ 越高反而可能降低固定耦合下的提取，因此需要 $Q_c\approx Q/2$ 匹配。**几何从不改变能量账本。**

### 8. 形式化与实物对应

`proofs/PhaseParametricTransducer.lean` 中的 Lean 4 形式化（33 组定理，服务器编译 6624 jobs，零 `sorry`/`admit`）证明了 RWA 特征值与阈值等价 $hQ>2$、$R_{ci}$ 判据与单调性、开/关差分规则、单期与 $n$ 期账本引理，以及显式的桥接非恒真反例。

| 符号 | 装置部件 |
|---|---|
| $F_\theta$, $\theta$ | 相位源天线杆、注入环、陶瓷绝缘栈 |
| $\omega_0$, $Q$ | 高 $Q$ 黄铜谐振环 |
| $h\cos(2\omega_0t+\phi)$, $\phi$ | 外/内绕线调制线圈、锁相反馈 |
| $\mu$, $R_{ci}$ | PCB 环形读出天线、四探针、读出前端 |
| $W_{\rm out}$、账本 | 整流负载与控制板安全状态机 |
| $\Delta U_{\rm nonEq}$ | 外部泵浦 / 非平衡相位自由能（未标定） |

标注渲染图（`assets/principle_annotated.png`、`assets/sphere_principle_annotated.png`）与 `ASSEMBLY.md` 把这条链路对应到机械零件与装配步骤。

### 9. 边界

$Q,\omega_0,h,\gamma,\sigma,\delta,\mu$ 全部未标定；$\theta\to\mu$ 耦合未经实验确认；慢包络模型不替代完整 Floquet 分析；本装置不声称多重宇宙本体或量子引力核心结构；任何净增益主张都必须闭合到外部泵浦与非平衡自由能账本。

## 复现

重型生成在 Linux 服务器上完成，产物已随仓库提供。

- 整机几何：`python3 scripts/gen_device.py` → `transducer.sculta` / `transducer_exploded.sculta`
- 球形变体：`python3 scripts/gen_sphere.py` → `assets/sphere_transducer*.sculta`
- 网格导出：`sculta eval --scene --out transducer.glb transducer.sculta`
- PCB 布线：`python3 scripts/route.py` → `pcb/route.json`
- PCB 布局：`python3 scripts/render_layout.py` → `pcb/layout.png`
- PBR 渲染：`node scripts/server_render.mjs <glb> <out.png> <az> <el> <size>`（Three.js + Playwright，无头 Chromium + SwiftShader）
- 标注渲染：`python3 scripts/annotate_sphere.py`

## 许可证

MIT — 见 [LICENSE](LICENSE)。
