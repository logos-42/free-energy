# 相位参量共振换能器：原理与形式化

> 本文给出装置的物理链路、关键不等式、判据与形式化结果。所有电气数值均未标定；
> 这是**原理验证**文档，不是已验证能量机器的说明。

## 1. 基本对象

相位振动物理学用四个对象描述装置：

| 对象 | 记号 | 作用 |
|---|---|---|
| 相位场 | \(\theta\) | 注入的相位自由度，是驱动源 |
| 闭包符号 | \(\sigma=\pm1\) | 紧致模 \(2\pi\)  wrapping 后的符号，决定半角旋量 |
| 质量取消变量 | \(\mu\) | \(m_{\rm eff}=s(1-\mu)\)，读出质量响应差 |
| 空间流偏离 | \(u\) | 相对共动流的偏离，进入 Gordon 型度规 |

装置要判决的问题只有一个：**当外部注入非平衡相位自由能时，高 Q 谐振器在参量阈值附近能否被放大、被 \(\mu/R_{ci}\) 读出、并被整流成可记账的输出。**

## 2. 参量共振方程

核心动力学是阻尼参量振子：

\[
\ddot x+2\gamma\dot x+\omega_0^2\bigl[1+h\cos(2\omega_0 t+\phi)\bigr]x
=\frac{F_\theta}{m_{\rm eff}}
\]

其中 \(\gamma\) 是阻尼率，\(\omega_0\) 是固有频率，\(h\) 是参量调制深度，\(\phi\) 是调制相位，\(F_\theta\) 是相位源驱动力。

在主共振 \(2\omega_0\) 的慢包络（旋转波近似，RWA）下，令包络向量 \(v=(a,b)\)，平均一步映射为

\[
\mathrm{envelopeStep}(v)=
\begin{pmatrix}
-\gamma & h\omega_0/4\\
h\omega_0/4 & -\gamma
\end{pmatrix}v
\]

两个特征模与特征值：

\[
(1,1):\quad \lambda_+=\frac{h\omega_0}{4}-\gamma,\qquad
(1,-1):\quad \lambda_-=-\Bigl(\gamma+\frac{h\omega_0}{4}\Bigr)
\]

\(\lambda_-\) 恒负，不增长。真正决定起振的是 \(\lambda_+\)。

## 3. 阈值

由 \(\lambda_+>0\) 得参量阈值：

\[
h>\frac{4\gamma}{\omega_0}
\]

引入品质因子 \(Q=\omega_0/(2\gamma)\)，则

\[
\frac{4\gamma}{\omega_0}=\frac{2}{Q}
\quad\Longrightarrow\quad
h>\frac{2}{Q}
\]

边界 \(h=4\gamma/\omega_0\) 处 \(\lambda_+=0\)（临界稳定）。未达阈值时 \(\lambda_+\le0\)，只能得到上界，不能反推本体被证伪。

**边界**：这是慢包络 RWA 下的严格线性代数结论，不是原二阶 ODE 的完整 Floquet/Mathieu 稳定性证明。

## 4. \(\mu/R_{ci}\) 读出

读出量是回旋频率的相对变化：

\[
R_{ci}=\frac{\omega_{ci}^{\rm on}}{\omega_{ci}^{\rm off}}-1
       =\frac{\mu}{1-\mu},\qquad \mu<1
\]

判决线取 \(3\sigma\)：

\[
R_{ci}>3\sigma
\quad\Longleftrightarrow\quad
\mu>\frac{3\sigma}{1+3\sigma}=:\mu_{\min}
\]

且 \(\mu_{\min}\in(0,1)\) 当 \(\sigma>0\)。\(R_{ci}\) 在 \(\mu<1\) 上严格递增；纯相位平移不改变 \(R_{ci}\)。

开/关对照通过当且仅当 \(\mu\) 改变；定义差分 \(\Delta R_{ci}=R_{ci}(\mu_{\rm on})-R_{ci}(\mu_{\rm off})\)，则

\[
\text{pass}\iff \Delta R_{ci}\ne0,\qquad
\Delta R_{ci}>0\iff \mu_{\rm off}<\mu_{\rm on}<1
\]

若只测到 \(R_{ci}\approx0\)（在分辨率 \(\delta\) 内），按既有 D1 口径停装置线，不追加投入。

## 5. 能量账本

单期账本：

\[
W_{\rm out}\le W_{\rm pump}+\Delta U_{\rm nonEq}
\]

推论：

- 平衡态 \(\Delta U_{\rm nonEq}=0\)：\(W_{\rm out}\le W_{\rm pump}\)；
- 零泵浦平衡态：\(W_{\rm out}\le0\)；
- 严格净增益 \(W_{\rm out}>W_{\rm pump}\) 要求 \(\Delta U_{\rm nonEq}>0\)。

多期累计（\(n\) 期求和）：

\[
\sum_{i=1}^{n}W_{{\rm out},i}
\le
\sum_{i=1}^{n}W_{{\rm pump},i}
+
\sum_{i=1}^{n}\Delta U_{{\rm nonEq},i}
\]

若每期 \(\Delta U_i\le0\)，则累计输出不超过累计泵浦；累计正净增益必然要求至少一期 \(\Delta U_i>0\)。

**结论**：平衡态真空零点能不能持续净取能。装置只转换外部泵浦或非平衡相位自由能。

## 6. 桥接不是定理

"达到参量阈值就必然看到 \(R_{ci}\) 响应"在代数上并不成立。存在达阈值但 \(R_{ci}\) 未达标的参数：

\[
(h,\gamma,\omega_0,r,\sigma)=(1,0,1,0,1)
\]

满足 \(h>4\gamma/\omega_0\) 而 \(r\not>3\sigma\)。因此 \(\theta\to\mu\) 的耦合只能作为**显式物理桥接假设**写进实验判据，不能由阈值定义推出，也不能由未达阈值反推证伪本体。

## 7. 形式化结果

形式化模块 `PhaseParametricTransducer.lean` 在 A100 服务器上以工具链 `lake` 编译通过：

```
Build completed successfully (6624 jobs)
```

零 `sorry` / `admit`。证明覆盖：

| 组 | 内容 |
|---|---|
| 1–10 | 阈值定义、\(Q\) 等价、\(R_{ci}\) 判据、纯平移不改 \(R_{ci}\)、开/关 bench、单期账本、平衡态上界、桥接条件式命题、互斥 |
| 11–16 | 慢包络矩阵两个特征模、阈值 ⇔ \(\lambda_+>0\) ⇔ \(hQ>2\)、边界 \(\lambda_+=0\) |
| 17–21 | \(R_{ci}>3\sigma\iff\mu>\mu_{\min}\)、\(\mu=0\) 不达标、\(\mu_{\min}\in(0,1)\)、\(R_{ci}\) 严格递增 |
| 22–25 | 开/关差分、纯平移差分为 0、差分 ≠0 ⇔ bench 通过、差分零点判别 |
| 26–29 | \(n\) 期账本求和、非平衡项非正 ⇒ 累计不超泵浦、零泵浦上界、正净增益必有非平衡项 |
| 30–33 | 桥接非恒真反例、阈值/判据完备二分、显式上界形式 |

源码见 `proofs/PhaseParametricTransducer.lean`（依赖主项目 `Hibs-Physics` 的 `FlowStateSpace`、`PhaseToMuTransducer`、`RciDecisionRule`）。

## 8. 与实物的对应

| 物理项 | 装置部件 |
|---|---|
| \(F_\theta\)、\(\theta\) | 相位源天线杆 + 注入环 + 陶瓷绝缘栈 |
| \(\omega_0\)、\(Q\) | 高 Q 黄铜谐振环 |
| \(h\cos(2\omega_0t+\phi)\)、\(\phi\) | 外/内绕线调制线圈 + 锁相反馈 |
| \(\mu\)、\(R_{ci}\) | PCB 环形读出天线 + 四探针 + 读出前端 |
| \(W_{\rm out}\)、账本 | 整流负载 + 控制板安全状态机 |
| \(\Delta U_{\rm nonEq}\) | 外部泵浦/非平衡相位自由能输入（未标定） |

见 `assets/principle_annotated.png` 的六步标注图，以及 `ASSEMBLY.md` 的装配工艺。

## 9. 诚实边界

- \(Q,\omega_0,h,\gamma,\sigma,\delta,\mu\) 全部未标定；
- \(\theta\to\mu\) 的真实耦合未实验确认；
- 慢包络模型不替代完整 Floquet 分析；
- 本装置不证明多重宇宙本体、不证明量子引力核心结构；
- 任何"净增益"结论都必须闭合到外部泵浦/非平衡自由能账本。
