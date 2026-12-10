# MPL Stand — Full Test Matrix (2026-06-11)

Work down in order. Ordering logic: (1) all uncoupled-stand runs before the ruler ever touches the stand,
(2) group by ACCEL position (moving the magnet accel is cheap, but fewer moves = fewer mistakes),
(3) ruler mounting = the big config change, do all coupled runs together, (4) speakers set up ONCE at the end
of the coupled block, (5) re-baseline the ruler last. Priorities: **P1 = must have**, P2 = strong value,
P3 = if time. If you run short, do every P1 top-to-bottom and skip the rest.

General settings (all runs): fs = 10 kHz; store raw time history; uniform window for taps (let ring-down decay
in-frame, df < 0.5 Hz); Hann/50%/≥50 avg for acoustic; 3–5 clean taps per run, reject double-hits; accel axis
= out-of-plane (normal to panel / ruler flat) unless noted — LOG THE AXIS EVERY RUN.

## Block 0 — Setup & bookkeeping (once, ~10 min) — P1
| # | Item |
|---|------|
| 0.1 | Weigh: ruler ___ g, accel+magnet ___ g, clamp ___ g |
| 0.2 | Measure ruler: total L, width, thickness; plan free span; accel offset from tip |
| 0.3 | Photo each setup as you go (with tape measure in frame); measure shield mount point from 2 frame edges |
| 0.4 | Trial tap: confirm no clipping, ring-down fully inside record, df < 0.5 Hz |
| 0.5 | Note speaker make/model + DAQ settings; save pink-noise WAV + (backup) 20–2000 Hz log sweep file |

## Block 1 — UNCOUPLED STAND (no ruler anywhere on stand)
MOUNT LOCATIONS (Andrew 2026-06-11): SHIELD mount = middle of the shield at its TOP edge (top-center,
logo side). BEAM mount (Block 6) = viewed from the logo side, TOP-LEFT, on the BACK wall of that top steel
beam. Joint = Jorgensen F-clamp both times (snug + fixed turn, marked grip point).

Accel position A = INTERFACE (planned ruler mount point on shield = TOP-CENTER of shield):
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 1.1 | P1 | interface | wrench tap @ interface (drive point) | local mobility at the mount — the 7004C source side |
| 1.2 | P1 | interface | tap @ far side / across stand | global frame modes, transfer path |
| 1.3 | P1 | interface | tap @ shield center | panel→interface transfer |
| 1.4 | P2 | interface | tap @ lower frame / near a foot | base/rocking modes — checks the fixed-feet SPC assumption |
| 1.5 | P2 | interface | tap @ interface, 3 levels (soft/med/hard) | linearity check (do peaks move with amplitude?) |

Accel position B = SHIELD CENTER:
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 1.6 | P1 | shield center | tap @ shield center (drive point) | panel modes — biggest model-discrepancy region |
| 1.7 | P2 | shield center | tap @ interface | reciprocity check vs 1.3 (free data-quality test) |
| 1.8 | P3 | shield center | tap @ far side | second transfer row |

Accel position C/D (quick QOI baselines, tap excitation):
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 1.9 | P2 | valve body | tap @ nearby frame | valve local mode baseline (QOI item) |
| 1.10| P2 | electronics box | tap @ nearby frame | box local mode baseline (QOI item) |

## Block 2 — RULER ALONE (clamped/magneted to a rigid edge AWAY from the stand, e.g. heavy bench)
Accel @ ruler tip:
| Run | Pri | Joint | Excitation | Purpose |
|-----|-----|-------|------------|---------|
| 2.1 | P1 | clamp | pull-&-release, medium amplitude ×3 | UNCOUPLED ruler fundamental + log-dec damping (the baseline) |
| 2.2 | P2 | clamp | pull-&-release @ small / medium / large amplitude | amplitude-dependent damping |
| 2.3 | P1 | clamp | light taps @ tip (fingernail/pen) | higher ruler modes, broadband |
| 2.4 | P2 | magnet | repeat 2.1 | clamp-vs-magnet joint stiffness/damping delta |
| 2.5 | P3 | clamp re-done | repeat 2.1 once | re-clamp setup variability |
| 2.6 | P3 | clamp | accel moved to mid-span, pull-&-release | 2nd shape point on the cantilever; note: tip mass changes → record geometry |

Sanity check before moving on (P1): does 2.1's frequency roughly match the cantilever-with-tip-mass hand calc?
If wildly off, check the free-span measurement and the clamp before mounting on the stand.

## Block 3 — COUPLED: ruler mounted ON THE SHIELD (top-right) — the headline block
Mount once; do ALL of these before touching the joint. Joint = clamp (or magnet — log which).
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 3.1 | P1 | ruler tip | pull-&-release ×3 | COUPLED ruler mode → shift/split vs 2.1 = the 7004C signature |
| 3.2 | P1 | ruler tip | light taps @ tip | coupled broadband, higher modes |
| 3.3 | P1 | interface (next to joint) | tap @ interface (drive point) | coupled interface response — look for the notch vs 1.1 |
| 3.4 | P1 | interface | tap @ ruler tip | cross-coupling transfer |
| 3.5 | P1 | shield center | tap @ shield center | coupled panel modes vs 1.6 |
| 3.6 | P2 | shield center | pull-&-release ruler tip | how much the ruler drives the panel |
| 3.7 | P2 | (re-mount the joint once) ruler tip | pull-&-release ×3 | mounting variability on the coupled result |
| 3.8 | P2 | ruler tip | swap joint (magnet↔clamp), pull-&-release ×3 | joint-stiffness bracket in the coupled config |
| 3.9 | P3 | ruler tip | tap @ far side of stand | does global frame excitation reach the ruler? |

## Block 4 — ACOUSTIC (held-out, coupled config left in place; speakers set up ONCE)
Freeze: same WAV (looped, 90 s records), same volume (tape the knob), same speaker spot (tape the floor, ~1 m).
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 4.1 | P1 | valve body | ambient 10 s, then pink noise 90 s | HELD-OUT QOI #1 |
| 4.2 | P1 | electronics box | ambient 10 s, then pink noise 90 s | HELD-OUT QOI #2 |
| 4.3 | P1 | reference point (interface or shield center — pick one, log it) | ambient 10 s, then pink noise 90 s | reference for transmissibility (input cancels) |
| 4.4 | P2 | ruler tip | pink noise 90 s | acoustic excitation of the coupled secondary |
| 4.5 | P3 | valve body | 20–2000 Hz slow log sweep | backup if pink-noise SNR at valves is weak |
| 4.6 | P3 | repeat 4.1 (same everything) | pink noise 90 s | acoustic repeatability check — validates the sequential-placement assumption |

## Block 5 — END-OF-DAY RE-BASELINE — P1 (5 min, do not skip)
| Run | Pri | Setup | Excitation | Purpose |
|-----|-----|-------|------------|---------|
| 5.1 | P1 | ruler alone, same as 2.1 | pull-&-release ×3 | did the joint/setup drift during the day? Brackets everything |

## Block 6 — IF TIME: ruler on the RIGID STEEL BEAM (top-left, BACK wall of the top beam; weak-coupling clean baseline)
| Run | Pri | Accel @ | Excitation | Purpose |
|-----|-----|---------|------------|---------|
| 6.1 | P2 | ruler tip | pull-&-release ×3 | coupled-on-rigid fundamental (expect ≈ uncoupled 2.1) |
| 6.2 | P2 | ruler tip | light taps | broadband on rigid mount |
| 6.3 | P3 | beam next to joint | tap @ beam (drive point) | interface response on the stiff side |

## Run log (fill one row per run — file naming: r{run#}_{accel-loc}_{excitation}.dxd)
| run# | block.run | accel loc + axis | excitation + loc | joint | fs | df | #taps/#avgs | file | notes (double-hits, clipping, drift) |
|------|-----------|------------------|------------------|-------|----|----|-------------|------|--------------------------------------|
|      |           |                  |                  |       |    |    |             |      |                                      |

P1-only fast path (~24 runs incl. repeats): 0.1–0.5, 1.1–1.3, 1.6, 2.1, 2.3, sanity check, 3.1–3.5, 4.1–4.3, 5.1.
