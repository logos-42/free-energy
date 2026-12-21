-- ProjectionPhysics — PhaseParametricTransducer：相位参量换能器的阈值与能量账本（P1–P10）
--
-- 把 PhaseParametricTransducer 控制板文档里的判据写成可编译内核，不引入新物理：
--   P1  参量阈值 h > 4γ/ω0 = 2/Q；
--   PPT2  品质因子 Q = ω0/(2γ) 时两阈值严格相等；
--   PPT3  R_ci 判据 r > 3σ；
--   PPT4  纯相位平移不改变 R_ci（复用 PhaseToMuTransducer）；
--   PPT5  开/关对照通过 ⇔ μ 改变；纯平移必失败；
--   PPT6  能量账本 W_out ≤ W_pump + ΔU_nonEq；
--   PPT7  平衡态（ΔU_nonEq=0）净输出不可能超过泵浦；
--   PPT8  零泵浦平衡态净输出 ≤ 0（零点能不能持续净取能）；
--   PPT9  未达阈值只能得 h ≤ 4γ/ω0，不能反推证伪 H1；
--   P10 判决分支互斥：达标且账本闭合 vs 未达标。
--
-- 复用 PhaseToMuTransducer.rci / RciBenchPair，不重复定义。
--
-- 严格化补充（P11–PPT33，补四个数学缺口）：
--   A. 阈值不再是裸定义：慢包络/旋转波映射的特征值 = hω0/4 − γ，
--      阈值 ⇔ 净增长率 > 0 ⇔ h·Q > 2；边界增长率为 0（P11–P16）。
--   B. R_ci 与 μ 打通：R_ci 判据 ⇔ μ > 3σ/(1+3σ)，μ=0 必不达标，
--      μ_min∈(0,1)，R_ci 在 (−∞,1) 严格递增（P17–PPT21）。
--   C. 开/关差分：bench 通过 ⇔ 差分 ≠0；纯相位平移差分为 0；
--      差分 >0 当且仅当开态 μ 更大（PPT22–PPT25）。
--   D. 能量账本从单期升到 n 期求和：每期非平衡项 ≤0 ⇒ 累计输出 ≤ 累计泵浦；
--      累计正净增益必有一期 ΔU_nonEq > 0（PPT26–PPT29）。
--   E. 边界：阈值与 R_ci 判决在代数上相互独立（PPT30 给出反例），
--      “阈值 → R_ci 响应”只能是显式物理桥接假设，不是定理。
--
-- 诚实边界：本模块不证明 θ→μ 本体存在，不给实验数值，不证明能量机器可行；
-- 慢包络映射是模型选择（主共振 RWA），不是原二阶 ODE 的 Floquet 完整证明。

import Mathlib.Basic.Real.Basic
import Mathlib.Tactic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset

import ProjectionPhysics.Explorations.FlowStateSpace
import ProjectionPhysics.Explorations.PhaseToMuTransducer
import ProjectionPhysics.Explorations.RciDecisionRule

namespace ProjectionPhysics.PhaseParametricTransducer

open ProjectionPhysics
open ProjectionPhysics.FlowStateSpace
open ProjectionPhysics.PhaseToMuTransducer
open ProjectionPhysics.RciDecisionRule
open scoped BigOperators

/-- P1：参量调制达阈值，h > 4γ/ω0。 -/
def parametricThreshold (h γ ω0 : ℝ) : Prop := h > 4 * γ / ω0

/-- 品质因子（模型选择）：Q = ω0 / (2γ)。 -/
noncomputable def qualityFactor (ω0 γ : ℝ) : ℝ := ω0 / (2 * γ)

/-- 用 Q 表达的同一阈值：h > 2/Q。 -/
def qualityFactorThreshold (h Q : ℝ) : Prop := h > 2 / Q

/-- PPT2：ω0>0、γ>0 时 2/Q = 4γ/ω0，两个阈值严格等价。 -/
theorem two_div_qualityFactor_eq (ω0 γ : ℝ) (hω0 : ω0 ≠ 0) (hγ : γ ≠ 0) :
    2 / qualityFactor ω0 γ = 4 * γ / ω0 := by
  unfold qualityFactor
  have h2γ : 2 * γ ≠ 0 := mul_ne_zero (by norm_num) hγ
  have hq : ω0 / (2 * γ) ≠ 0 := div_ne_zero hω0 h2γ
  field_simp [h2γ, hq]
  ring

theorem threshold_iff_qualityThreshold (h γ ω0 : ℝ) (hω0 : ω0 ≠ 0) (hγ : γ ≠ 0) :
    parametricThreshold h γ ω0 ↔
      qualityFactorThreshold h (qualityFactor ω0 γ) := by
  unfold parametricThreshold qualityFactorThreshold
  rw [two_div_qualityFactor_eq ω0 γ hω0 hγ]

/-- PPT3：R_ci 判决阈值（文档口径 3σ）。 -/
def rciCriterion (r σ : ℝ) : Prop := r > 3 * σ

/-- σ≥0 时 r>3σ ⇒ r>0。 -/
theorem rciCriterion_pos (r σ : ℝ) (hσ : 0 ≤ σ) (hr : rciCriterion r σ) : 0 < r := by
  unfold rciCriterion at hr
  nlinarith

/-- PPT4：纯相位平移不改变 R_ci（直接复用）。 -/
theorem phaseShiftDoesNotChangeR (s : FlowState) (φ : ℝ) :
    rci (shiftPhase s φ).mu = rci s.mu := by
  exact shiftPhase_rci_eq s φ

/-- PPT5：开/关对照通过 ⇔ μ 改变（复用 bench 判据）。 -/
theorem ppt_bench_pass_iff_mu_change (P : RciBenchPair) :
    P.pass ↔ P.on.mu ≠ P.off.mu := by
  exact PhaseToMuTransducer.bench_pass_iff_mu_change P

/-- 纯平移作为驱动时 bench 必失败。 -/
theorem ppt_pure_phase_shift_bench_fails (s : FlowState) (φ : ℝ) (hμ : s.mu < 1) :
    ¬ ({ off := s, on := shiftPhase s φ,
          off_lt_one := hμ, on_lt_one := by simpa using hμ } : RciBenchPair).pass := by
  exact PhaseToMuTransducer.pure_phase_shift_bench_fails s φ hμ

/-- PPT6：能量账本。W_out ≤ W_pump + ΔU_nonEq。 -/
def energyLedger (wOut wPump nonEq : ℝ) : Prop := wOut ≤ wPump + nonEq

/-- PPT7：平衡态（无外部非平衡自由能）净输出不超过泵浦。 -/
theorem equilibrium_output_le_pump (wOut wPump : ℝ)
    (h : energyLedger wOut wPump 0) : wOut ≤ wPump := by
  unfold energyLedger at h
  simpa using h

/-- PPT8：零泵浦平衡态净输出 ≤ 0 —— 平衡态真空零点能不能持续净取能。 -/
theorem zero_pump_equilibrium_nonpositive (wOut : ℝ)
    (h : energyLedger wOut 0 0) : wOut ≤ 0 := by
  unfold energyLedger at h
  simpa using h

/-- 严格净增益要求非平衡项为严格正。 -/
theorem strict_gain_requires_nonEquilibrium (wOut wPump nonEq : ℝ)
    (h : energyLedger wOut wPump nonEq) (hgain : wPump < wOut) : 0 < nonEq := by
  unfold energyLedger at h
  linarith

/-- PPT9：未达阈值只能得到 h ≤ 4γ/ω0；不反推证伪 H1。 -/
theorem subthreshold_only_gives_bound (h γ ω0 : ℝ)
    (hnot : ¬ parametricThreshold h γ ω0) : h ≤ 4 * γ / ω0 := by
  unfold parametricThreshold at hnot
  exact le_of_not_gt hnot

/-- 若显式假设「R_ci 达标必须已达参量阈值」，则未达阈值 ⇒ R_ci 未达标。
    这是接口条件式命题，物理桥接 unproven；不假设时不得由此反推证伪 H1。 -/
theorem subthreshold_fails_given_bridge (h γ ω0 r σ : ℝ)
    (hbridge : rciCriterion r σ → parametricThreshold h γ ω0)
    (hnot : ¬ parametricThreshold h γ ω0) : ¬ rciCriterion r σ := by
  intro hr
  exact hnot (hbridge hr)

/-- P10：达标 + 账本闭合 与 未达标 互斥。 -/
theorem reached_and_not_reached_exclusive (h γ ω0 : ℝ)
    (hok : parametricThreshold h γ ω0) (hnot : ¬ parametricThreshold h γ ω0) : False :=
  hnot hok

-- ============================================================
-- 严格化补充（P11–PPT33）
-- ============================================================

/-- 慢包络/旋转波模型下的参量驱动速率 hω0/4（模型选择，非新物理）。 -/
noncomputable def envelopeDrive (h ω0 : ℝ) : ℝ := h * ω0 / 4

/-- 慢包络净增长率：驱动速率 − 阻尼 γ。 -/
noncomputable def envelopeGain (h γ ω0 : ℝ) : ℝ := envelopeDrive h ω0 - γ

/-- 主共振旋转波近似下的平均包络一步映射：
    (a,b) ↦ (−γa + hω0/4·b, hω0/4·a − γb)。 -/
noncomputable def envelopeStep (h γ ω0 : ℝ) (v : ℝ × ℝ) : ℝ × ℝ :=
  (-γ * v.1 + envelopeDrive h ω0 * v.2,
   envelopeDrive h ω0 * v.1 - γ * v.2)

/-- P11：对称模 (1,1) 是包络映射的特征向量，特征值 = envelopeGain。 -/
theorem envelopeStep_mode_plus (h γ ω0 : ℝ) :
    envelopeStep h γ ω0 (1, 1) = (envelopeGain h γ ω0, envelopeGain h γ ω0) := by
  apply Prod.ext
  · simp [envelopeStep, envelopeGain, envelopeDrive]; ring
  · simp [envelopeStep, envelopeGain, envelopeDrive]

/-- P12：反对称模 (1,−1) 的特征值为 −(γ + hω0/4)（恒负）。 -/
theorem envelopeStep_mode_minus (h γ ω0 : ℝ) :
    envelopeStep h γ ω0 (1, -1) =
      (-(γ + envelopeDrive h ω0), γ + envelopeDrive h ω0) := by
  apply Prod.ext
  · simp [envelopeStep, envelopeDrive]; ring
  · simp [envelopeStep, envelopeDrive]; ring

/-- P13：阈值定义 ⇔ 包络净增长率严格为正。 -/
theorem threshold_iff_envelopeGain_pos (h γ ω0 : ℝ) (hω0 : 0 < ω0) :
    parametricThreshold h γ ω0 ↔ 0 < envelopeGain h γ ω0 := by
  unfold parametricThreshold envelopeGain envelopeDrive
  change 4 * γ / ω0 < h ↔ 0 < h * ω0 / 4 - γ
  rw [div_lt_iff₀ hω0]
  constructor <;> intro hh <;> linarith

/-- P14：达阈值 ⇔ h·Q > 2（无分式形式，Q=ω0/(2γ)）。 -/
theorem threshold_iff_two_lt_h_mul_Q (h γ ω0 : ℝ)
    (hω0 : 0 < ω0) (hγ : 0 < γ) :
    parametricThreshold h γ ω0 ↔ 2 < h * qualityFactor ω0 γ := by
  unfold parametricThreshold qualityFactor
  have h2γ : 0 < 2 * γ := by positivity
  have hrw : h * (ω0 / (2 * γ)) = h * ω0 / (2 * γ) := by ring
  rw [hrw, lt_div_iff₀ h2γ]
  change 4 * γ / ω0 < h ↔ 2 * (2 * γ) < h * ω0
  rw [div_lt_iff₀ hω0]
  constructor <;> intro hh <;> linarith

/-- P15：未达阈值 ⇒ 包络净增长率 ≤ 0（稳定不增长）。 -/
theorem subthreshold_envelopeGain_nonpos (h γ ω0 : ℝ) (hω0 : 0 < ω0)
    (hnot : ¬ parametricThreshold h γ ω0) : envelopeGain h γ ω0 ≤ 0 := by
  by_contra hg
  exact hnot ((threshold_iff_envelopeGain_pos h γ ω0 hω0).2 (lt_of_not_ge hg))

/-- P16：阈值边界 h = 4γ/ω0 上净增长率恰为 0（临界稳定）。 -/
theorem gain_zero_at_threshold_boundary (γ ω0 : ℝ) (hω0 : ω0 ≠ 0) :
    envelopeGain (4 * γ / ω0) γ ω0 = 0 := by
  unfold envelopeGain envelopeDrive
  field_simp [hω0]
  ring

/-- R_ci 的开/关差分读数。 -/
noncomputable def rciDelta (μon μoff : ℝ) : ℝ := rci μon - rci μoff

/-- P17：R_ci 达标 ⇔ 对应 μ 超过 3σ 下限 μ_min=3σ/(1+3σ)。 -/
theorem rciCriterion_rci_iff_muThreshold (μ σ : ℝ) (hμ : μ < 1) (hσ : 0 < σ) :
    rciCriterion (rci μ) σ ↔ muThreshold3σ σ < μ := by
  change RciDecisionRule.Pass3σ μ σ ↔ muThreshold3σ σ < μ
  exact pass3σ_iff_mu_gt_threshold hμ hσ

/-- P18：未达标 ⇔ μ ≤ μ_min。 -/
theorem not_rciCriterion_rci_iff_mu_le_threshold (μ σ : ℝ) (hμ : μ < 1) (hσ : 0 < σ) :
    ¬ rciCriterion (rci μ) σ ↔ μ ≤ muThreshold3σ σ := by
  rw [rciCriterion_rci_iff_muThreshold μ σ hμ hσ]
  exact not_lt

/-- P19：μ=0 时 R_ci=0，在 σ≥0 下必不达标。 -/
theorem rci_zero : rci 0 = 0 := by
  unfold rci
  norm_num

theorem mu_zero_fails_criterion (σ : ℝ) (hσ : 0 ≤ σ) :
    ¬ rciCriterion (rci 0) σ := by
  unfold rciCriterion
  rw [rci_zero]
  linarith

/-- PPT20：σ>0 时 μ_min 位于 (0,1) 内。 -/
theorem muThreshold3σ_pos {σ : ℝ} (hσ : 0 < σ) : 0 < muThreshold3σ σ := by
  have h3 : 0 < 3 * σ := by positivity
  have := muMinOfResolution_pos h3
  rwa [muMinOfResolution_three_sigma] at this

theorem muThreshold3σ_lt_one {σ : ℝ} (hσ : 0 < σ) : muThreshold3σ σ < 1 := by
  have h3 : 0 < 3 * σ := by positivity
  have := muMinOfResolution_lt_one h3
  rwa [muMinOfResolution_three_sigma] at this

/-- PPT21：μ<1 时 R_ci 严格递增。 -/
theorem rci_strictMono {μ ν : ℝ} (hμν : μ < ν) (hν : ν < 1) :
    rci μ < rci ν := by
  have hμ : μ < 1 := lt_trans hμν hν
  rw [rci_eq_div μ hμ, rci_eq_div ν hν]
  have h2 : 0 < 1 - μ := by linarith
  have h1 : 0 < 1 - ν := by linarith
  rw [div_lt_div_iff₀ h2 h1]
  nlinarith [hμν]

/-- PPT22：开/关差分 > 0 当且仅当开态 μ 大于关态 μ。 -/
theorem rciDelta_pos_of_lt {μoff μon : ℝ} (hlt : μoff < μon) (hon : μon < 1) :
    0 < rciDelta μon μoff := by
  unfold rciDelta
  have h := rci_strictMono hlt hon
  linarith

/-- PPT23：bench 通过 ⇔ 开/关差分非零。 -/
theorem ppt_bench_pass_iff_rciDelta_ne_zero (P : RciBenchPair) :
    P.pass ↔ rciDelta P.on.mu P.off.mu ≠ 0 := by
  unfold RciBenchPair.pass rciDelta
  exact sub_ne_zero.symm

/-- PPT24：纯相位平移的开/关差分为 0。 -/
theorem shiftPhase_rciDelta_zero (s : FlowState) (φ : ℝ) :
    rciDelta (shiftPhase s φ).mu s.mu = 0 := by
  unfold rciDelta
  rw [shiftPhase_rci_eq s φ, sub_self]

/-- PPT25：μ<1 时差分为 0 ⇔ 开/关 μ 相等。 -/
theorem rciDelta_zero_iff {μ ν : ℝ} (hμ : μ < 1) (hν : ν < 1) :
    rciDelta μ ν = 0 ↔ μ = ν := by
  unfold rciDelta
  rw [sub_eq_zero]
  exact rci_eq_iff_mu_eq_of_lt_one hμ hν

/-- PPT26：n 期账本求和仍闭合：
    Σ W_out ≤ Σ W_pump + Σ ΔU_nonEq。 -/
theorem ledger_sum_le (n : ℕ) (wOut wPump nonEq : ℕ → ℝ)
    (h : ∀ i ∈ Finset.range n, energyLedger (wOut i) (wPump i) (nonEq i)) :
    ∑ i ∈ Finset.range n, wOut i ≤
      ∑ i ∈ Finset.range n, wPump i + ∑ i ∈ Finset.range n, nonEq i := by
  have hsum : ∑ i ∈ Finset.range n, wOut i ≤
      ∑ i ∈ Finset.range n, (wPump i + nonEq i) := by
    exact Finset.sum_le_sum h
  rwa [Finset.sum_add_distrib] at hsum

/-- PPT27：每期 ΔU_nonEq ≤ 0 ⟹ 累计输出不超过累计泵浦。 -/
theorem cumulative_no_net_gain_of_nonEq_nonpos (n : ℕ)
    (wOut wPump nonEq : ℕ → ℝ)
    (h : ∀ i ∈ Finset.range n, energyLedger (wOut i) (wPump i) (nonEq i))
    (hnonEq : ∀ i ∈ Finset.range n, nonEq i ≤ 0) :
    ∑ i ∈ Finset.range n, wOut i ≤ ∑ i ∈ Finset.range n, wPump i := by
  have hsum := ledger_sum_le n wOut wPump nonEq h
  have hne : ∑ i ∈ Finset.range n, nonEq i ≤ 0 := by
    have hle : ∑ i ∈ Finset.range n, nonEq i ≤
        ∑ _i ∈ Finset.range n, (0 : ℝ) :=
      Finset.sum_le_sum (fun i hi => hnonEq i hi)
    simpa using hle
  linarith

/-- PPT28：零泵浦 + 每期 ΔU_nonEq ≤ 0 ⟹ 累计输出 ≤ 0。 -/
theorem zero_pump_cumulative_nonpositive (n : ℕ) (wOut nonEq : ℕ → ℝ)
    (h : ∀ i ∈ Finset.range n, energyLedger (wOut i) 0 (nonEq i))
    (hnonEq : ∀ i ∈ Finset.range n, nonEq i ≤ 0) :
    ∑ i ∈ Finset.range n, wOut i ≤ 0 := by
  have hsum := cumulative_no_net_gain_of_nonEq_nonpos n wOut (fun _ => 0) nonEq h hnonEq
  simpa using hsum

/-- PPT29：累计正净增益必然要求某一期 ΔU_nonEq > 0。 -/
theorem positive_net_gain_requires_some_nonEq_positive (n : ℕ)
    (wOut wPump nonEq : ℕ → ℝ)
    (h : ∀ i ∈ Finset.range n, energyLedger (wOut i) (wPump i) (nonEq i))
    (hgain : ∑ i ∈ Finset.range n, wPump i < ∑ i ∈ Finset.range n, wOut i) :
    ∃ i ∈ Finset.range n, 0 < nonEq i := by
  by_contra hcontra
  have hall : ∀ i ∈ Finset.range n, nonEq i ≤ 0 := by
    intro i hi
    by_contra hpos
    exact hcontra ⟨i, hi, lt_of_not_ge hpos⟩
  have hle := cumulative_no_net_gain_of_nonEq_nonpos n wOut wPump nonEq h hall
  linarith

/-- PPT30：阈值与 R_ci 决策在代数上相互独立：
    存在达阈值但 R_ci 不达标的参数（故「阈值 ⇔ 必然 R_ci 响应」
    是额外物理假设，不是代数定理）。 -/
theorem bridge_not_tautology :
    ∃ h γ ω0 r σ : ℝ,
      parametricThreshold h γ ω0 ∧ ¬ rciCriterion r σ := by
  refine ⟨1, 0, 1, 0, 1, ?_, ?_⟩
  · unfold parametricThreshold; norm_num
  · unfold rciCriterion; norm_num

/-- PPT31：阈值判决的完备二分。 -/
theorem threshold_dichotomy (h γ ω0 : ℝ) :
    parametricThreshold h γ ω0 ∨ ¬ parametricThreshold h γ ω0 := by
  by_cases hh : parametricThreshold h γ ω0
  · exact Or.inl hh
  · exact Or.inr hh

/-- PPT32：R_ci 判据的完备二分。 -/
theorem rciCriterion_dichotomy (r σ : ℝ) :
    rciCriterion r σ ∨ ¬ rciCriterion r σ := by
  by_cases hh : rciCriterion r σ
  · exact Or.inl hh
  · exact Or.inr hh

/-- PPT33：否定的显式上界形式。 -/
theorem not_threshold_iff_le (h γ ω0 : ℝ) :
    ¬ parametricThreshold h γ ω0 ↔ h ≤ 4 * γ / ω0 := by
  unfold parametricThreshold
  exact not_lt

theorem not_rciCriterion_iff_le (r σ : ℝ) :
    ¬ rciCriterion r σ ↔ r ≤ 3 * σ := by
  unfold rciCriterion
  exact not_lt

end ProjectionPhysics.PhaseParametricTransducer
