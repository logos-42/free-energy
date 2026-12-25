# Spherical Variant (R = 100 mm)

A spherical-cavity geometry variant of the phase parametric resonance transducer. It changes **geometry and surface-loss estimate only**; it does not change the energy ledger or the threshold physics.

> **Honesty boundary**: the numbers below are estimates from an ideal-metal, surface-resistance-dominated model (mode form factor 1, no dielectric/radiation/aperture/joint losses). They are not measured Q values and not a calibrated operating point. A passive resonator obeys \(W_{\rm out}\le W_{\rm pump}+\Delta U_{\rm nonEq}\); in equilibrium \(W_{\rm out}\le W_{\rm pump}\), and at zero pump \(W_{\rm out}\le 0\). Geometry is not an energy source.

## Geometry

| Quantity | Value |
|---|---|
| Shell radius \(R\) | 0.10 m (wall 3.5 mm, copper) |
| Lowest cavity mode \(f\approx 0.437\,c/R\) | 1.309 GHz |
| Mode volume \(V=\tfrac43\pi R^3\) | 4.189 L |
| Surface area \(A=4\pi R^2\) | 1256.6 cm² |
| \(A/V\) | 30.0 m⁻¹ |
| \(V/A\) | 0.0333 m |

## Q and threshold estimate (same volume, surface-loss model)

\[
Q\approx\frac{\omega\mu_0}{2R_s}\frac{V}{A},\qquad
R_s=\sqrt{\frac{\omega\mu_0}{2\sigma}}\approx 9.31\ \mathrm{m\Omega},\qquad
h_{\rm th}=\frac{2}{Q}.
\]

| Shape (same \(V=4.189\) L) | Size | \(A\) | \(A/V\) | \(Q\) estimate | \(h_{\rm th}\) |
|---|---|---:|---:|---:|---:|
| Sphere \(R=0.100\) m | Ø 20 cm | 1256.6 cm² | 30.0 m⁻¹ | 18,500 | 1.08e-4 |
| Cylinder \(r=8.74\) cm, \(h=17.47\) cm | — | 1438.5 cm² | 34.3 m⁻¹ | 16,200 | 1.24e-4 |
| Cube side 16.12 cm | — | 1559.1 cm² | 37.2 m⁻¹ | 14,900 | 1.34e-4 |

- Sphere vs cube: \(Q\) ratio ≈ 1.24 (+24%); threshold \(h_{\rm th}\) lower by ≈ 19%.
- Sphere vs cylinder: \(Q\) ratio ≈ 1.145 (+14%); threshold lower by ≈ 13%.
- This is a geometric upper-bound argument; volume/radiation/coupling losses or roughness/assembly gaps can shrink or erase the gain.

## Energy / efficiency ledger

- Critical coupling \(Q_c=Q/2\), input \(P_{\rm in}=1\) W: stored energy \(U=2P_{\rm in}/\omega\approx 2.43\times10^{-10}\) J, uniform-field estimate \(H\approx 0.30\) A/m. Producing 1 J output ideally still needs about 1 J pump / ~1 s.
- \(W_{\rm out}\le W_{\rm pump}+\Delta U_{\rm nonEq}\); equilibrium \(\Delta U_{\rm nonEq}=0\Rightarrow W_{\rm out}\le W_{\rm pump}\); zero pump \(\Rightarrow W_{\rm out}\le 0\).
- Fixed extraction \(Q_c=1000\): sphere \(\eta_c=Q_c/Q\approx 5.4\%\) vs cube 6.7% — higher \(Q\) can lower fixed-coupling extraction; match \(Q_c\approx Q/2\).
- Net output > pump requires \(\Delta U_{\rm nonEq}>0\) or an additional input; spherical geometry does not provide either.

## 3D model and renders

Generated with `sculta` (mm units) and rendered on a Linux server with Three.js PBR + Playwright headless Chromium.

| Path | Content |
|---|---|
| `assets/sphere_iso.png` | Closed spherical device, PBR iso view |
| `assets/sphere_front.png` / `assets/sphere_top.png` | Front and top views |
| `assets/sphere_cutaway.png` / `assets/sphere_cutaway_front.png` | Cutaway (open +X half) showing resonator ring, 2ω0 modulation windings, readout ring, phase source |
| `assets/sphere_exploded.png` | Exploded view (upper hemisphere lifted 90 mm) |
| `assets/sphere_principle_annotated.png` | Annotated principle view (6 callouts + estimates) |
| `assets/sphere_transducer.glb` / `.sculta` | Closed device, 1540 parts |
| `assets/sphere_transducer_cutaway.glb` / `.sculta` | Cutaway device, 1500 parts |
| `assets/sphere_transducer_exploded.glb` / `.sculta` | Exploded device, 1524 parts |
| `scripts/gen_sphere.py` | Spherical device generator (sculta) |
| `scripts/annotate_sphere.py` | Annotated render generator (PIL) |

### What the model contains

- Copper spherical shell \(R=100\) mm, wall 3.5 mm, equator flange with 16 bolts, top glass observation window with brass bezel, 3 radial ports on the lower hemisphere.
- Interior: Ø100 mm brass resonator ring with phase-wave helix, two pairs of annular \(2\omega_0\) modulation windings (copper helix on phenolic formers), PCB readout ring (8 SMD + 4 gold probes), ceramic phase-source stack with gold emitter, bottom feedthrough gland and wiring.
- Base (R=155 mm) with control PCB (A–F blocks, 12 nets routed, 24 vias).

### Reproducing

```bash
python3 scripts/gen_sphere.py
sculta eval --scene --out assets/sphere_transducer.glb assets/sphere_transducer.sculta
sculta eval --scene --out assets/sphere_transducer_cutaway.glb assets/sphere_transducer_cutaway.sculta
sculta eval --scene --out assets/sphere_transducer_exploded.glb assets/sphere_transducer_exploded.sculta
node scripts/server_render.mjs assets/sphere_transducer.glb assets/sphere_iso.png 35 20 1400
python3 scripts/annotate_sphere.py
```

## Open items

- No measured \(Q_{\rm sphere}/Q_{\rm cube}\), no calibrated \(h_{\rm th}\), no \(\theta\to\mu\) coupling measurement.
- Test plan: same-volume sphere vs cube single-mode \(Q\), \(R_{ci}\), on/off \(h_{\rm th}\), blind batches; vary \(R\) to test \(Q\propto V/A\); sweep \(Q_c\) for extraction.
- If \(W_{\rm out}>W_{\rm pump}\) is observed, audit pump power, thermal/stored energy (\(\Delta U_{\rm nonEq}\)), and sensors before any claim.
