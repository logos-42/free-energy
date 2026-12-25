# Phase Parametric Resonance Transducer

A phase-parametric resonance transducer: a desktop verification device for testing whether a driven non-equilibrium phase free energy can be amplified, read out, and rectified through a high-Q resonator at the parametric threshold.

> **Scope and honesty**: This repository contains **designs, 3D models, routing data, rendering scripts, physical principles, assembly process, and formal proofs**. It is a *principle-verification* artifact, not a validated energy machine. All electrical values (Q, ω₀, h, γ, μ coupling, gains, thresholds) are **uncalibrated**. Equilibrium vacuum zero-point energy cannot be continuously extracted; only externally pumped / non-equilibrium phase free energy is metered here.

## Repository layout

```
PRINCIPLE.md  full physical principle, equations, thresholds, and formal results
ASSEMBLY.md   manufacturing and assembly process, test decisions, tooling
SPHERE.md     spherical-cavity variant: geometry, Q/threshold estimates, energy ledger
assets/       high-quality renders and 3D models (cylindrical device + spherical variant)
pcb/          controller board layout, 3D model, and autorouting result
proofs/       Lean 4 formalization (PhaseParametricTransducer.lean)
scripts/      generators: device/PCB geometry, A* router, layout renderer, PBR renderer
assembly/     cleaned bill of materials (TR-01…TR-22)
dimensions.csv part dimensions (source of truth for the drawings)
LICENSE       MIT
```

## Physics in one line

The rotating-wave envelope of

\[
\ddot x + 2\gamma\dot x + \omega_0^2[1+h\cos(2\omega_0 t+\phi)]x = F_\theta/m_{\rm eff}
\]

has an eigenvalue \(\lambda_+ = h\omega_0/4 - \gamma\). The parametric threshold is

\[
h > \frac{4\gamma}{\omega_0} = \frac{2}{Q}.
\]

The readout is a cyclotron-frequency shift \(R_{ci}=\omega_{ci}^{\rm on}/\omega_{ci}^{\rm off}-1\), with decision line \(R_{ci}>3\sigma\). The energy ledger is \(\Sigma W_{\rm out}\le\Sigma W_{\rm pump}+\Sigma\Delta U_{\rm nonEq}\).

## What is included

| Path | Content |
|---|---|
| `assets/transducer_iso.png` | Full-device PBR render (studio lighting, soft shadows) |
| `assets/transducer_front.png` / `transducer_top.png` | Orthographic-style PBR views |
| `assets/transducer_exploded.png` | Exploded assembly render |
| `assets/principle_annotated.png` | Render with six-step physical-chain annotation |
| `assets/transducer.glb` / `.sculta` | Full device: 1559 parts, glass observation lid, wound coils, readout ring, source stack, embedded controller |
| `assets/sphere_iso.png` / `sphere_front.png` / `sphere_top.png` | Spherical variant PBR renders (R = 100 mm copper shell, equator flange, top window, radial ports) |
| `assets/sphere_cutaway.png` / `sphere_cutaway_front.png` | Spherical cutaway renders showing resonator ring, 2ω0 windings, readout ring, phase source |
| `assets/sphere_exploded.png` / `sphere_principle_annotated.png` | Spherical exploded and annotated principle renders |
| `assets/sphere_transducer*.glb` / `.sculta` | Spherical device models: closed (1540 parts), cutaway (1500), exploded (1524) |
| `SPHERE.md` | Spherical design: geometry, Q/threshold table (sphere/cylinder/cube), energy ledger, boundaries |
| `pcb/layout.png` | Controller layout with **real A\* routing**: 204 pads, 12 nets (all routed), 24 vias |
| `pcb/board_iso.png` | Controller board PBR render |
| `pcb/route.json` | Routed segments, vias, and statistics |
| `PRINCIPLE.md` | Physical chain, RWA eigenvalue derivation, threshold, R_ci criterion, energy ledger, honesty boundary |
| `ASSEMBLY.md` | Datum, assembly order, critical processes, test decisions, tooling |
| `proofs/PhaseParametricTransducer.lean` | Lean 4 formalization: 33 theorem groups, server-built (6624 jobs), zero `sorry`/`admit` |
| `assembly/bom.csv` | Cleaned mechanical BOM (TR-01…TR-22) |
| `scripts/` | Reproducible generators (sculta geometry, A\* router, PIL layout, Three.js PBR renderer) |

## Reproducing

All heavy generation was done on a Linux server; the local machine only receives the outputs.

- Device geometry: `python3 scripts/gen_device.py` → `transducer.sculta` / `transducer_exploded.sculta`
- Spherical variant geometry: `python3 scripts/gen_sphere.py` → `sphere_transducer*.sculta`
- Meshing: `sculta eval --scene --out transducer.glb transducer.sculta`
- PCB routing: `python3 scripts/route.py` → `pcb/route.json`
- PCB layout: `python3 scripts/render_layout.py` → `pcb/layout.png`
- PBR renders: `node scripts/server_render.mjs <glb> <out.png> <az> <el> <size>` (Three.js + Playwright, headless Chromium with SwiftShader)

## License

MIT — see [LICENSE](LICENSE).
