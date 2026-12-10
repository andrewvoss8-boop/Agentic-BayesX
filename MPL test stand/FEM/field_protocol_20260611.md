# MPL Stand — Scrappy Modal Test Field Protocol (2026-06-11)

Single MMF single-axis accel (magnet mount) + Dewe43-A + DewesoftX. Wrench taps + home speakers.
Secondary = stainless ruler (magnet bonds → ferromagnetic). NO force channel → see "What we can/can't claim".
Goal: data to feed a coarse FEM + high-discrepancy Bayesian update → robust QOI with held-out coverage.

## 0. What we can / cannot claim (set expectations BEFORE collecting)
- SOLID (no force needed): natural **frequencies**, **damping**, coupled−uncoupled **frequency shift/split**,
  qualitative "which mode is alive where" (rove the sensor), held-out **transmissibility** (output/output ratio).
- NOT available from 1 sensor + no force: calibrated apparent mass M(f) in kg, force-limiting knockdown,
  clean force-normalized mode shapes / MAC, absolute acceleration level (g) prediction.
- Implication: calibrate the model on FREQUENCIES (like ShockSat); 7004C shown as a frequency-domain
  *interaction*; QOI reported as transfer behavior + intervals, not absolute g (unless we add an input proxy).

## 1. The two things that make or break today's data
1. **SAVE RAW TIME HISTORIES**, not just Dewesoft FFT screenshots. We must re-window/re-analyze offline.
2. **Get clean UNCOUPLED baselines BEFORE you attach the ruler**, and change ONE variable at a time.

## 2. DAQ / sensor settings
- **Sample rate ≥ 5 kHz (prefer 10 kHz).** Captures modes to ~1–2 kHz, resolves damping, avoids aliasing.
- **Check for clipping:** do one trial tap, confirm the time history is NOT railed; back off tap force if so.
- **Accel axis:** single-axis → point it along the motion you care about = **out-of-plane** (normal to the
  panel / normal to the ruler flat) for bending modes. **Write down the axis at every location.**
- **Record length (impacts):** long enough that the ring-down **decays inside the frame** → use a **uniform
  (rectangular) window**, NO exponential window (it fakes damping). Aim **df < 0.5 Hz** (record ≥ ~3–4 s) so the
  coupled split is resolvable. With DewesoftX FFT: raise line resolution until df < 0.5 Hz.
- **Acoustic (stationary):** Welch/averaged FFT — **Hann window, 50% overlap, ≥ 50 averages.** (Averages live
  across time segments of one record, unlike impacts which average across separate hits.)

## 3. Tap (wrench) discipline
- **3–5 clean taps per location, averaged.** Inspect each time history; **reject double-hits** (wrench bounce).
- Tap **perpendicular** to the surface, consistent direction. **Do NOT tap on/near the accel** (near-field).
- Re-do the whole mount (re-clamp / re-stick) **once** to capture setup variability — gold for the uncertainty story.

## 4. Configurations to capture (shield mount first; beam if time)
Phase A — UNCOUPLED baselines (no ruler on the stand yet):
- A1 stand-alone: accel @ shield-center, tap shield-center → panel modes.
- A2 stand-alone: accel @ interface (top-right mount point), tap interface → local mobility there.
- A3 stand-alone: accel @ interface, tap **far side / across stand** → global transfer.
- A4 ruler-alone: magnet/clamp ruler to a rigid edge, accel @ tip, tap tip → **uncoupled ruler frequency**.

Phase B — COUPLED (ruler mounted on the shield):
- B1 accel @ ruler tip, tap tip → coupled ruler mode (compare to A4 = the shift/split = 7004C signature).
- B2 accel @ interface/mount, tap interface → coupled interface response (look for the notch).
- B3 accel @ shield-center, tap shield → coupled panel modes (compare to A1).
- B4 accel @ interface, tap ruler tip → cross-coupling transfer.
- Repeat B once after **re-clamping**; if time, repeat with **magnet vs clamp** to bound the joint.

Phase C — ACOUSTIC held-out (QOI = valves + electronics box):
- Use a **repeatable** speaker signal at FIXED level + position: slow sine sweep 20 Hz→2 kHz OR pink noise.
- C1 accel @ valves → response PSD.   C2 accel @ electronics box → response PSD.
- C3 accel @ reference (interface or shield), **same signal/level/position** → reference PSD (for transmissibility).
- If DewesoftX can log the speaker drive signal as a channel, RECORD IT (gives an input-referenced ratio).
  Optional upgrade: a phone/USB mic near the structure as an input proxy.

Phase D — (if time) repeat Phase B on the **rigid steel beam** = weak-coupling clean baseline.

## 5. Measure + photograph ONCE (ties test to FEM nodes — do not skip)
- Masses: ruler (___ g), accel+magnet (___ g, teaching doc said 22.4), clamp (___ g).
- Ruler: total length, free span (clamp→tip), width, thickness, accel distance from root.
- Mount on shield: distances from the two nearest frame edges (so we know which panel region/grid).
- One **photo per setup** with a tape measure / ruler for scale.

## 6. Run log (fill one row per run)
| run# | phase | config (cpl/uncpl, where mounted) | join (clamp@torque / magnet) | accel loc + axis | tap loc + dir / acoustic signal | fs (Hz) | df (Hz) | #taps/#avgs | file name | notes (double-hits, clipping) |
|------|-------|-----------------------------------|------------------------------|------------------|---------------------------------|---------|---------|-------------|-----------|-------------------------------|
|      |       |                                   |                              |                  |                                 |         |         |             |           |                               |

## 7. Notes / caveats to record live
- Magnet mount adds mass + a contact stiffness (high-freq roll-off, usually >few kHz → fine below 1 kHz). On the
  thin shield the magnet+accel mass is part of the coupled system — note its location each run.
- The clamp is the biggest knob on the ruler frequency. Measure the uncoupled ruler freq (A4) FIRST; let the
  Bayesian update carry residual clamp uncertainty as discrepancy.
- If a peak looks wrong, suspect window/df/averaging before blaming the structure.
