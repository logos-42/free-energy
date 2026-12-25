# Phase Parametric Resonance Transducer

[中文](README.zh-CN.md) | English

A desktop principle-verification device for testing whether externally supplied, non-equilibrium phase free energy can be amplified near a parametric threshold, read out through a mass-cancellation channel, and rectified into an auditable output.

> **Scope and honesty**: This repository contains designs, 3D models, routing data, rendering scripts, physical principles, assembly process, and Lean formal proofs. It is a *principle-verification* artifact, **not a validated energy machine**. All electrical values ($Q,\omega_0,h,\gamma,\mu$, coupling, gains, thresholds) are **uncalibrated**. Equilibrium vacuum zero-point energy cannot be continuously extracted; only externally pumped / non-equilibrium phase free energy is metered here.

## Physical chain in one paragraph

A phase source injects $\theta$ and drives $F_\theta$ into a high-$Q$ resonator. Modulation coils impose a $2\omega_0$ parametric drive at depth $h$ and phase $\phi$, with phase-locked feedback holding the loop near threshold. When the parametric gain exceeds damping, the resonator envelope grows; a readout antenna and four probes measure the cyclotron-frequency shift $R_{ci}$, which is the observable of the mass-cancellation variable $\mu$. A rectifier and control state machine meter the output against the pump and the non-equilibrium energy ledger. Detailed principle, assembly, and spherical geometry notes live in `PRINCIPLE.md`, `ASSEMBLY.md`, and `SPHERE.md`.

## Mathematical derivation

### 1. Driven damped parametric oscillator

The core dynamics is a harmonic oscillator whose stiffness is modulated at twice its natural frequency:

$$
\ddot x + 2\gamma\dot x + \omega_0^2[1+h\cos(2\omega_0 t+\phi)]x = \frac{F_\theta}{m_{\mathrm{eff}}},
$$

where $\gamma$ is the damping rate, $\omega_0$ the natural angular frequency, $h$ the modulation depth, $\phi$ the modulation phase, and $F_\theta$ the drive from the phase source.

### 2. Slow-envelope reduction (rotating-wave approximation)

Write the oscillation as a slowly varying complex amplitude $A(t)$ on the carrier $e^{-i\omega_0 t}$:

$$
x(t) = \mathrm{Re} [A(t)e^{-i\omega_0 t}], |\dot A|\ll \omega_0|A|.
$$

Then

$$
\dot x = \mathrm{Re} [(\dot A-i\omega_0 A)e^{-i\omega_0 t}], 
\ddot x = \mathrm{Re} [(\ddot A-2i\omega_0\dot A-\omega_0^2 A)e^{-i\omega_0 t}].
$$

Dropping $\ddot A$ (slow envelope) and substituting into the equation of motion gives

$$
\ddot x+2\gamma\dot x+\omega_0^2 x
= \mathrm{Re} [(-2i\omega_0\dot A-2i\gamma\omega_0 A)e^{-i\omega_0 t}].
$$

For the parametric term, expand $\cos(2\omega_0 t+\phi)=\frac{1}{2}(e^{i(2\omega_0t+\phi)}+e^{-i(2\omega_0t+\phi)})$ and $x=\frac{1}{2}(Ae^{-i\omega_0t}+A^{\ast}e^{i\omega_0t})$. Four products appear: two oscillate at $3\omega_0$, and the resonant one carries the **conjugate** amplitude $A^{\ast}$ back onto $e^{-i\omega_0 t}$:

$$
[\omega_0^2h\cos(2\omega_0 t+\phi)x]_{\mathrm{resonant}}
= \frac{\omega_0^2 h}{2}e^{-i\phi}A^{\ast} e^{-i\omega_0 t}.
$$

Matching the complex amplitudes of $e^{-i\omega_0 t}$ (with $F_\theta/m_{\mathrm{eff}}=\mathrm{Re}[f_\theta e^{-i\omega_0t}]$) yields

$$
-2i\omega_0\dot A - 2i\gamma\omega_0 A + \frac{\omega_0^2 h}{2}e^{-i\phi}A^{\ast} = f_\theta ,
$$

and dividing by $-2i\omega_0$,

$$
\dot A = -\gamma A + \frac{i h\omega_0}{4}e^{-i\phi}A^{\ast} + f_\theta',
 f_\theta'=\frac{i f_\theta}{2\omega_0}.
$$

The modulation phase $\phi$ only rotates the quadrature frame, so set $\phi=0$ and write $A=u+iv$. Using $iA^{\ast}=v+iu$ separates the equation into two real linear equations:

$$
\dot u = -\gamma u + \frac{h\omega_0}{4}v + f_u,
\dot v = -\gamma v + \frac{h\omega_0}{4}u + f_v.
$$

The additive forcing $f_\theta'$ shifts the steady-state amplitude but does **not** change the eigenvalues that decide whether the homogeneous envelope grows.

### 3. Eigenmodes and parametric threshold

The two eigenvectors $(1,1)$ and $(1,-1)$ give

$$
\lambda_+ = \frac{h\omega_0}{4}-\gamma,
\lambda_- = -(\gamma+\frac{h\omega_0}{4}).
$$

$\lambda_-<0$ for $\gamma,h,\omega_0>0$, so that mode always decays. Growth of the in-phase envelope requires $\lambda_+>0$:

$$
\frac{h\omega_0}{4}>\gamma
 \Longleftrightarrow 
h>\frac{4\gamma}{\omega_0}.
$$

Defining the quality factor $Q=\omega_0/(2\gamma)$, i.e. $4\gamma/\omega_0=2/Q$, the threshold becomes

$$
 h>\frac{4\gamma}{\omega_0}=\frac{2}{Q} , 
\lambda_+=0\ \mathrm{at}\ h=\frac{4\gamma}{\omega_0}.
$$

Below threshold $\lambda_+\le0$ only bounds the growth rate; it does **not** falsify the underlying phase-to-mass hypothesis. **Boundary**: this is an exact linear-algebra result for the slow-envelope RWA system, not a full Floquet/Mathieu stability proof of the original second-order ODE.

### 4. Readout and the 3-sigma decision line

The effective inertial mass is parameterized by the mass-cancellation variable $\mu$,

$$
m_{\mathrm{eff}}=s(1-\mu),
$$

with $\mu<1$ so the effective mass stays positive. For a cyclotron-like mode $\omega_{ci}\propto 1/m_{\mathrm{eff}}$, turning the phase drive on changes the frequency ratio by

$$
\frac{\omega_{ci}^{\mathrm{on}}}{\omega_{ci}^{\mathrm{off}}}
= \frac{m_{\mathrm{eff}}^{\mathrm{off}}}{m_{\mathrm{eff}}^{\mathrm{on}}}
= \frac{s}{s(1-\mu)}
= \frac{1}{1-\mu},
$$

hence the readout observable is

$$
 R_{ci}=\frac{\omega_{ci}^{\mathrm{on}}}{\omega_{ci}^{\mathrm{off}}}-1
=\frac{1}{1-\mu}-1=\frac{\mu}{1-\mu} .
$$

Because $\mathrm{d}R_{ci}/\mathrm{d}\mu=1/(1-\mu)^2>0$, $R_{ci}$ is strictly increasing on $\mu<1$. Imposing the $3\sigma$ decision line and solving for $\mu$ (denominator $1-\mu>0$):

$$
R_{ci}>3\sigma
\iff \frac{\mu}{1-\mu}>3\sigma
\iff \mu>3\sigma(1-\mu)
\iff \mu>\mu_{\min}=\frac{3\sigma}{1+3\sigma} ,
$$

with $\mu_{\min}\in(0,1)$ for $\sigma>0$. A pure phase translation leaves $\mu$ unchanged and therefore leaves $R_{ci}$ unchanged. Defining the on/off difference $\Delta R_{ci}=R_{ci}(\mu_{\mathrm{on}})-R_{ci}(\mu_{\mathrm{off}})$:

$$
\mathrm{pass}\iff \Delta R_{ci}\ne0,
\Delta R_{ci}>0\iff \mu_{\mathrm{off}}<\mu_{\mathrm{on}}<1.
$$

If $R_{ci}\approx0$ within the resolution $\delta$, the device line stops rather than accumulating further investment.

### 5. Energy ledger

Over one experimental cycle, the first law with losses and a non-equilibrium free-energy term gives

$$
 W_{\mathrm{out}}\le W_{\mathrm{pump}}+\Delta U_{\mathrm{nonEq}} .
$$

Immediate corollaries:

- equilibrium ($\Delta U_{\mathrm{nonEq}}=0$): $W_{\mathrm{out}}\le W_{\mathrm{pump}}$;
- zero-pump equilibrium: $W_{\mathrm{out}}\le0$;
- strict net gain $W_{\mathrm{out}}>W_{\mathrm{pump}}$ requires $\Delta U_{\mathrm{nonEq}}>0$.

Summing over $n$ cycles:

$$
\sum_{i=1}^{n}W_{\mathrm{out},i}
\le
\sum_{i=1}^{n}W_{\mathrm{pump},i}
+
\sum_{i=1}^{n}\Delta U_{\mathrm{nonEq},i}.
$$

If every cycle has $\Delta U_i\le0$, the cumulative output cannot exceed the cumulative pump; any cumulative positive net gain requires at least one cycle with $\Delta U_i>0$. **Conclusion**: equilibrium vacuum zero-point energy cannot be continuously extracted; this device only converts external pump or non-equilibrium phase free energy.

### 6. The bridge from threshold to readout is not a theorem

"Crossing the parametric threshold necessarily produces an $R_{ci}$ response" does **not** follow algebraically. The parameter point

$$
(h,\gamma,\omega_0,r,\sigma)=(1,0,1,0,1)
$$

satisfies $h>4\gamma/\omega_0=0$ while $r\le3\sigma=3$. Therefore the coupling $\theta\to\mu$ must be entered explicitly as a physical bridging hypothesis in the experimental criterion; it is neither derivable from the threshold definition nor falsifiable by failing to reach threshold.

### 7. Spherical-cavity geometry, quality factor, and threshold estimate

For a spherical copper shell of radius $R=0.10\ \mathrm{m}$ (wall 3.5 mm), the lowest cavity root is $ka\approx2.7437$, giving

$$
f\approx\frac{2.7437}{2\pi}\frac{c}{R}\approx0.437\frac{c}{R}\approx1.309\ \mathrm{GHz},
 \omega=8.225\times10^9\ \mathrm{rad/s}.
$$

The mode volume, surface area, and geometric ratio are

$$
V=\frac43\pi R^3=4.189\ \mathrm{L}, 
A=4\pi R^2=1256.6\ \mathrm{cm^2}, 
\frac{V}{A}=\frac{R}{3}=0.0333\ \mathrm{m}, \frac{A}{V}=30.0\ \mathrm{m^{-1}}.
$$

With copper conductivity $\sigma_{\mathrm{Cu}}=5.96\times10^7\ \mathrm{S/m}$, the surface resistance is

$$
R_s=\sqrt{\frac{\omega\mu_0}{2\sigma_{\mathrm{Cu}}}}\approx9.31\ \mathrm{m\Omega}.
$$

Under the ideal-metal, surface-loss-dominated model (mode form factor 1, no dielectric/radiation/aperture/joint loss), the quality factor scales with $V/A$:

$$
Q\approx\frac{\omega\mu_0}{2R_s}\frac{V}{A}\approx18{,}500,
h_{\mathrm{th}}=\frac{2}{Q}\approx1.08\times10^{-4}.
$$

At the same volume $V=4.189\ \mathrm{L}$, a cube has side $s=(3V/4\pi)^{1/3}=16.12\ \mathrm{cm}$ and $A=6s^2=1559.1\ \mathrm{cm^2}$ ($A/V=37.2\ \mathrm{m^{-1}}$, $Q\approx14{,}900$); a cylinder $r=8.74\ \mathrm{cm}, h=17.47\ \mathrm{cm}$ has $A=1438.5\ \mathrm{cm^2}$ ($A/V=34.3\ \mathrm{m^{-1}}$, $Q\approx16{,}200$). Hence the sphere gives $Q_{\mathrm{sphere}}/Q_{\mathrm{cube}}\approx1.24$ (+24%) and $Q_{\mathrm{sphere}}/Q_{\mathrm{cylinder}}\approx1.145$ (+14.5%), lowering $h_{\mathrm{th}}$ by ≈19% and ≈13% respectively. This is a geometric upper bound, not a measured gain.

At critical coupling $Q_c=Q/2$ with $P_{\mathrm{in}}=1\ \mathrm{W}$, the circulating power is $P_{\mathrm{circ}}=2P_{\mathrm{in}}$ and the stored energy is

$$
U=\frac{P_{\mathrm{circ}}}{\omega}=\frac{2}{\omega}\approx2.43\times10^{-10}\ \mathrm{J},
H\approx\sqrt{\frac{2U}{\mu_0 V}}\approx0.30\ \mathrm{A/m}.
$$

Producing 1 J of output ideally still requires ≈1 J of pump energy. For a fixed external coupling $Q_c=1000$, the extraction ratio $\eta_c=Q_c/Q$ is 5.4% for the sphere versus 6.7% for the cube: higher $Q$ can lower fixed-coupling extraction, so $Q_c\approx Q/2$ matching is required. **Geometry never alters the energy ledger.**

### 8. Formalization and hardware correspondence

The Lean 4 formalization in `proofs/PhaseParametricTransducer.lean` (33 theorem groups, server-built with 6624 jobs, zero `sorry`/`admit`) proves the RWA eigenvalues and threshold equivalence $hQ>2$, the $R_{ci}$ criterion and monotonicity, the on/off difference rules, the single- and $n$-period ledger lemmas, and the explicit non-constant bridge counterexample.

| Symbol | Physical part |
|---|---|
| $F_\theta$, $\theta$ | Phase-source antenna rod, injection ring, ceramic insulator stack |
| $\omega_0$, $Q$ | High-$Q$ brass resonator ring |
| $h\cos(2\omega_0t+\phi)$, $\phi$ | Outer/inner wound modulation coils, phase-locked feedback |
| $\mu$, $R_{ci}$ | PCB annular readout antenna, four probes, readout front end |
| $W_{\mathrm{out}}$, ledger | Rectified load and controller safety state machine |
| $\Delta U_{\mathrm{nonEq}}$ | Externally pumped / non-equilibrium phase free energy (uncalibrated) |

Annotated renders (`assets/principle_annotated.png`, `assets/sphere_principle_annotated.png`) and `ASSEMBLY.md` map this chain to mechanical parts and assembly steps.

### 9. Boundary

$Q,\omega_0,h,\gamma,\sigma,\delta,\mu$ are all uncalibrated; the $\theta\to\mu$ coupling is not experimentally confirmed; the slow-envelope model does not replace full Floquet analysis; no claim is made about many-worlds ontology or quantum-gravity core structure; any net-gain claim must close against the external pump and non-equilibrium free-energy ledger.

## Reproducing

Heavy generation was done on a Linux server; outputs are shipped ready to use.

- Device geometry: `python3 scripts/gen_device.py` → `transducer.sculta` / `transducer_exploded.sculta`
- Spherical variant: `python3 scripts/gen_sphere.py` → `assets/sphere_transducer*.sculta`
- Meshing: `sculta eval --scene --out transducer.glb transducer.sculta`
- PCB routing: `python3 scripts/route.py` → `pcb/route.json`
- PCB layout: `python3 scripts/render_layout.py` → `pcb/layout.png`
- PBR renders: `node scripts/server_render.mjs <glb> <out.png> <az> <el> <size>` (Three.js + Playwright, headless Chromium with SwiftShader)
- Annotated renders: `python3 scripts/annotate_sphere.py`

## License

MIT — see [LICENSE](LICENSE).
