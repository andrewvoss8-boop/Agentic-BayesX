# F0 — mechanism, hardware evidence, and discriminating checks (written BEFORE any calibration)

## 1. What the knobs are (references, not vibes)
NASTRAN PSHELL fields (MSC/NX QRG conventions, verified against the delivered deck and this
program's fe_core implementation, `fe_core.py` L116–184):
- **12I/T³ (`bend_ratio`)** — ratio of actual bending inertia to the solid-homogeneous t³/12.
  Enters the element EXACTLY linearly: Db = E·t³·bend_ratio/(12(1−ν²)). br>1 ⇒ the section is
  bending-stiffer than a uniform plate of thickness t (doublers, lands, ribs, corner radii).
- **TS/T (`ts_t`)** — transverse-shear correction factor κ (Mindlin/first-order shear theory);
  NASTRAN default 5/6 (Reissner). Enters exactly linearly: Ds = G·κ·t. Large κ ⇒ shear-rigid ⇒
  the Kirchhoff (thin-plate) limit: the element loses its transverse-shear compliance.
- Both are STIFFNESS-ONLY (mass untouched). The delivered deck has BOTH at NASTRAN defaults for
  all 18 PSHELLs (verified: `references/shocksat_hardware/FEM/FEM_20211021/*.blk`, fields blank).

## 2. What the three regions physically are (deck + drawings + photos + pptx, all local)
| PID | deck file | model | hardware (drawing) |
|---|---|---|---|
| 601 | Top_Brackets | two intersecting 1.0-in shell webs at x=0/y=0, z 45.4–57.4, FEM mass 9.24 lb | four machined 1-in-thick gusset brackets, 2.31 lb each (pptx s61) = 9.24 lb; measured 9.43 lb (weights xlsx); bolted top-box→tray-plate load path |
| 401 | Cross_Beam | flat 0.125-in cross plate at z=42.4, 1.51 lb | dwg 1288615: AL 6061-T6 .125 SHEET, 17.7×17.7 cross, bolted (8× Ø.266 center + 2× per arm end) onto angle-bracket legs INSIDE the AL tube; FEM mass matches 1.48 lb measured |
| 302 | Angle_Brackets | 0.13-in shell, z≈42.0–42.3 | dwg 1288614: 1.5×1.5×.125 AL ANGLE, 4×, 2 bolts/leg. **The deliverer ALREADY raised t to 0.13 "to capture the corner radius stiffness" and added a diagonal element row (pptx s58) — precedent for effective-stiffness compensation on exactly this part** |

Context: the survey θ_MAP has demanded extra stiffness in these groups all along
(cross_beam ×1.46, angle_brackets ×1.30, plates ×1.29 — study theta_map_wide.json).

## 3. Mechanism candidate (plain English)
The three regions are the bolted tray-support load path. The uniform-shell idealization omits,
at each part: (601) the 3-D behavior of squat 1-in gussets (in-plane aspect L/t ≈ 4–12, at/beyond
shell-theory validity) plus bolt-spider load transfer; (401) composite bending action of the
clamped bolt lands where the sheet is doubled by the angle legs (~18% of the plate area; full
composite action would give smeared 12I/t³ up to ≈ +126%, so +23% needs only partial action —
IN RANGE); (302) corner-radius stiffening beyond the flat-leg idealization (deliverer precedent).
All three omissions are STIFFNESS-UNDERESTIMATES, the direction both knobs push.

## 4. Discriminating checks (designs + reading rules pre-registered in out/f0/checks.json)
- **(a) control region — the decisive one.** Same edit (br 1.2328, ts 5.0) on PID 203 (thin
  0.122-in welded top-box wall; no thick section, no bolt lands, no corner radius):
  exact sub-200 **+0.1540** vs A1 +0.1137 ⇒ control delta **+0.0403 = 57% of the winner's +0.0711**.
  ≥ the pre-registered 50% threshold ⇒ **the majority of the gain is generic stiffening, not
  region-specific mechanism.**
- **(b) construction range: PASS.** +23% bending inertia is within what bolt lands/doublers/corner
  radii support (quantified above); ts→Kirchhoff on a 1-in gusset moves the idealization toward
  the 3-D block behavior; deliverer precedent on 302; survey-θ context agrees in direction.
- **(c) residual signature: GRADED, NOT LOCALIZED.** Winner-vs-A1 per-channel held-out deltas are
  LARGEST on the mechanism regions (Top_Brackets Z +0.114 / Y +0.090, Rectangular_Plates Y +0.093
  vs boxes +0.056–0.077) — but everything improves; and the model's 142–189 Hz cluster pairs
  10–30 Hz LOW (too soft), which stiffening partially re-pairs (188.6-Hz mode MAC 0.62→0.77).

## 5. Verdict logic (pre-registered three-way rule)
- NOT PLAUSIBLE-MECHANISM (as a physical correction): check (a) fails the locality test — 57% of
  the gain reproduces on a mechanism-dissimilar region.
- NOT UNPHYSICAL: direction, location, and magnitude are all physically coherent and
  construction-supported ((b) PASS, (c) graded the right way); the knob is not a wrong-physics
  fudge, it is an under-constrained effective-stiffness compensation.
- ⇒ **EFFECTIVE-PROXY**: usable as a LABELED calibration device; never claimed as a physical
  model correction. Deliverable under that label; the F0 "report, do not deliver" branch is NOT
  triggered (that requires UNPHYSICAL).

## 6. Region set for calibration (rule D0-D, fixed here)
{601, 401, 302} + 3 mechanism-and-residual-justified additions: **501** (Rectangular_Plates:
0.777-in thick bolted plates; worst Y residual 0.90 dex; largest non-601 per-channel delta),
**301** (other angle-bracket property: same corner mechanism as 302), **701** (Top_Circular_Plate:
0.777-in bolted tray plate, moderate residual, same thick/bolted class). NO geometry warp
parameter: 401 is verifiably flat per its drawing (flatness not implicated). 6 regions × (br, ts)
= **12 parameters**.
