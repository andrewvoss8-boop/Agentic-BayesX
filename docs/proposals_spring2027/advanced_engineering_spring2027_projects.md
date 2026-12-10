# **Advanced Engineering — Spring 2027 Vibration, Uncertainty & Lightweighting Projects**

**McCallie School Engineering Department — Instructor:** Andrew Voss — **Updated:** December 2026

# **Course Framing: Why Textbook Engineering Breaks on Real Rockets**

In textbook mechanics, supports are infinitely rigid, bolt preloads never change, and every problem has a single exact answer. In real aerospace structural dynamics, **every time a technician unbolts and re-torques a payload bracket, its resonant frequencies and peak loads shift**—and traditional industry shortcuts like `FEM + 6 dB` routinely under-predict responses near structural notches while 10x stacks of worst-case assumptions make flight hardware needlessly heavy.

This semester, your engineering team will step into a real aerospace loads-and-dynamics workflow. Using desktop electrodynamic shakers, high-speed optical tracking, MEMS accelerometers, Bambu 3D printers, and Python Bayesian notebooks, you will design, shake, unbolt, rebuild, and lightweight real structural brackets under uncertainty.

# **1\. Shared Classroom Lab Stack & Tournament Scoring**

## **Tabletop Vibration & Sensing Stack (\~\$65 per Lab Station)**

* **Excitation Base:** Dayton Audio `BST-1` or `TT25-8` tactile bass shaker mounted to a compliant 80/20 or plywood baseplate, driven by a 50W mini class-D amplifier and laptop Python (`sounddevice`) generating swept-sine and band-limited random vibration spectra (20–300 Hz).  
* **Instrumentation:** Two I2C/SPI digital MEMS accelerometers (one on the driven base, one on the payload tip) read via Raspberry Pi Pico / Arduino, paired with 240 fps smartphone slow-motion optical dot tracking (and a shared 400–1,000 fps global-shutter USB3 lab camera for high-speed mode-shape checks).  
* **Fabrication:** Shop-built two-piece bolted aluminum clevis brackets, swappable rigid metal vs. elastomeric (neoprene/Sorbothane) grommet bushings, and Bambu Lab 3D-printed TPU/PETG compliant inserts.

## **How Predictions & Designs Are Scored**

Aerospace loads engineers face an asymmetric trade-off: **under-predicting a peak load breaks the vehicle, while wildly over-predicting wastes launch mass.** Instead of grading on a single guess, teams submit a **90% Upper/Interval Prediction** before a blind test and compete on the proper **Interval Score**:

`Interval Score = (90% Interval Width) + 20 × (Amount Measured Peak Falls Outside Your Bounds)`

* **Lowest score wins:** A team that is overconfident and misses the rebuilt peak pays a massive `20x` penalty, while a team that adds lazy 10x padding loses on interval width and structural mass\!

# **2\. Spring 2027 Classroom Project Matrix**

| Project ID & Title | Format & Duration | Core Engineering Question | Hardware & Tools | Primary Deliverable | Key Pros | Challenges to Watch |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **C1. The Clevis Rebuild Margin Tournament** | Core Class Module (3-student teams, 3–4 weeks) | How much does peak vibration shift when a bolted clevis bracket is completely disassembled and rebuilt—and can a Bayesian model beat fixed safety factors? | Tabletop tactile shaker, 2-piece bolted clevis bracket, dual MEMS accels, 240 fps phone, Python Bayesian sheet | Blind 90% prediction on a rival-rebuilt bracket \+ teardown scatter report | Visceral, competitive introduction to repeat noise vs. rebuild uncertainty; mirrors real Orion/spacecraft testing | Teams must control bolt torque order and wire strain relief cleanly so cables don't corrupt readings |
| **C2. Deleting the 250+ Hz Solo-Tray Rule ("Beat the Rocket Spec")** | Team Design-Test Challenge (3–4 weeks) | When does adding damped strut isolation let us delete a heavy "first mode \> 250 Hz" stiffness rule and cut 30%+ of tray mass safely? | Paired heavy (\>250 Hz) vs. thin (\~115 Hz) aluminum trays, rigid vs. elastomeric clevis bushings, shaker \+ loudspeaker | Mass-vs-damage tradeoff plot \+ live random-PSD survival demo & acoustic-bypass check | Directly models a live launch-vehicle lightweighting problem; dramatic visual difference on the shaker | Must check 2D rocking modes and direct acoustic panel pressure so a thin tray doesn't fail via a hidden path |
| **C3. Bayesian Optimization of 3D-Printed Architected Clevis Isolators** | Team Elective / Capstone Track (4 weeks) | Can a Gaussian Process active-learning loop design a 3D-printed compliant clevis insert that minimizes vibration per gram in 12 prints? | Bambu 3D printer (TPU / PETG), tabletop shaker, dual MEMS accels, Python GP optimizer notebook | Best-performing printed isolator \+ GP convergence curve vs. solid bushing baseline | Combines parametric CAD, rapid 3D printing, and machine-learning experiment design | Print settings (infill, orientation, cooling) must stay consistent across batches so the GP learns real geometry effects |

# **3\. Detailed Project Briefs (StatFEM Digital Twin Template)**

## **Project C1: The Clevis Rebuild Margin Tournament**

*(Core Class Module — Uncertainty Quantification & Bolted Joint Dynamics)*

**Framing.** If you tap or shake the exact same bolted bracket three times without touching the wrench, the resonant peak barely moves—tricking engineers into thinking their model is hyper-accurate. Unbolt that clevis and bolt it back together, and contact patches shift enough to move resonant frequencies and peak amplitudes dramatically. In this tournament, your team gets three baseline shakes and two practice rebuilds before handing your disassembled bracket to a rival team for a blind qualification rebuild.

**1\. Big Problem / Need:** Standard lab courses teach students to fit one deterministic curve to one static setup, hiding the build-to-build joint variability that dominates real spacecraft hardware risk.

**2\. What Awesomeness Happens:** Students experience firsthand why intervals calibrated only on same-build repeats fail on newly installed hardware—and use Bayesian updating to set defensible engineering margins.

**3\. Prior Work & Knowledge Gaps:** Inspired directly by the European Orion bolted-beam benchmark (where 90% intervals trained on retightening missed 4 of 4 rebuilt resonant frequencies) and NASA's ShockSat campaign.

**4\. Objective:** Assemble a two-piece bolted clevis payload bracket, measure within-build repeatability vs. across-rebuild scatter over 20–250 Hz, calibrate a 2-parameter Python Bayesian model (joint stiffness \+ damping \+ rebuild variance), and achieve the lowest Interval Score on a blind rival-reassembled shake test.

**5\. Approach:**

* **Phase 1 (Repeatability Floor):** Run 4 consecutive sine sweeps without touching the bolts; measure sensor and sweep noise.  
* **Phase 2 (Rebuild Calibration):** Completely unbolt, remove pins/shims, and re-torque 3 times; fit prior-to-posterior joint parameters in the provided Jupyter workbook.  
* **Phase 3 (Blind Shake-Off):** Seal your 90% peak transmissibility interval; a rival team reassembles your bracket to the nominal spec and runs the deciding sweep.

**6\. Deliverables & Grading:** Lab notebook with separated repeat-vs-rebuild variance plots, sealed prediction log, post-reveal error diagnosis, and team tournament reflection.

## **Project C2: Deleting the 250+ Hz Solo-Tray Stiffness Rule via Isolator Roll-Off**

*(Aerospace Partner Spec-Reform Challenge — Structural Lightweighting & Coupled Dynamics)*

**Framing.** Launch-vehicle specs often mandate that every secondary avionics or fluid-line tray have its first solo bending mode above `250 Hz`. Meeting that stiffness rule forces thick plates and heavy ribs. Yet if the tray mounts on damped elastomeric strut isolators that roll off vibration above `60–80 Hz`, does a lightweight `115 Hz` tray actually experience more damage—or can the `250 Hz` rule be deleted to save 30%+ mass?

**1\. Big Problem / Need:** Pushing bending frequency up by 2.2x requires \~4.8x higher bending stiffness (f ∝ √(k/m)), imposing severe mass penalties across dozens of rocket brackets.

**2\. What Awesomeness Happens:** Teams prove experimentally and probabilistically when isolation beats brute-force stiffness—and discover the two real engineering traps (**multi-point rocking modes** and **direct acoustic sound-pressure bypass**) that can ambush a flexible tray\!

**3\. Prior Work & Knowledge Gaps:** Connects 1-DOF isolator transmissibility theory with multi-point aerospace secondary-structure dynamics and probabilistic isolator scatter (±30% stiffness/damping variation).

**4\. Objective:** Test a heavy stiff tray (\>250 Hz target scale) on rigid bushings against a 30%+ lighter thin tray on elastomeric clevis bushings under a random-vibration PSD, keeping a fragile payload indicator below its trip threshold while surviving an "acoustic bypass" loudspeaker check.

**5\. Approach:**

* Model isolator roll-off uncertainty in Python across ±30% bushing stiffness and damping ratios.  
* Shake both rigid-heavy and isolated-light trays under matched base input PSDs; measure payload RMS acceleration (`GRMS`) and high-speed video rocking motion.  
* Aim a high-output speaker tone directly at the thin tray's panel resonance while the base shaker is quiet to measure direct acoustic bypass vs. structure-borne isolation.

**6\. Deliverables & Grading:** 2-page Aerospace Spec-Waiver Memo recommending whether to delete, relax, or keep the stiffness floor, backed by measured transmissibility curves and 95% damage bounds.

## **Project C3: Bayesian Optimization of 3D-Printed Architected Clevis Isolators ("Mini-Hyperstructures")**

*(Design & Machine-Learning Elective Track — Additive Manufacturing \+ Active Learning)*

**Framing.** Instead of guessing isolator shapes by intuition, your team will pair a Bambu 3D printer with a **Gaussian Process (GP) Bayesian Optimizer**—letting an uncertainty-aware algorithm choose each next 3D-printed clevis flexure geometry to crush vibration transmission at minimum weight within a strict budget of 12 prints.

**1\. Big Problem / Need:** 3D-printed compliant lattices exhibit nonlinear geometry and material damping that linear CAD solvers mispredict, while printing hundreds of trial parts wastes time and filament.

**2\. What Awesomeness Happens:** Students run the exact closed-loop scientific machine-learning pattern used in Purdue's Predictive Science Lab—watching the GP balance exploration (testing uncertain regions) and exploitation (refining low-vibration winners).

**3\. Prior Work & Knowledge Gaps:** Adapts Mr. Voss's Spring additively manufactured I-beam Bayesian Optimization lab from static bending to dynamic vibration attenuation.

**4\. Objective:** Define a 3-parameter CAD clevis insert (e.g., flexure wall thickness `0.8–2.4 mm`, arch angle `15°–60°`, TPU/PETG infill `15%–80%`), run 4 seed prints \+ 8 GP-selected prints, and beat a solid-bushing control on `Payload_GRMS × Isolator_Mass`.

**5\. Approach:** Batch-print candidate inserts (under 25 minutes print time each), test each on the tabletop shaker under a locked 20–250 Hz random spectrum, log transmissibility into the GP notebook to generate the next Expected Improvement geometry, and re-test the top winner across 3 fresh prints to measure print-to-print scatter.

**6\. Deliverables & Grading:** Display board of the 12 printed inserts ordered by round, GP surrogate evolution plots, and blind shake-off against a human-intuition control design.

# **4\. Suggested 4-Week Studio Arc & Station Prep Checklist**

* **Week 1 — Build & Baseline Noise Floor:** Assemble tabletop shaker stations, verify accelerometer units (`g`) and 240 fps scale bars, measure hit-to-hit / sweep-to-sweep repeatability on a fixed bracket.  
* **Week 2 — Teardowns, Rebuilds & Bayesian Calibration:** Execute joint teardowns (C1), paired stiff-vs-isolated tray sweeps (C2), or initial 4 seed prints (C3); update Python uncertainty notebooks.  
* **Week 3 — Blind Qualification & Active-Learning Iteration:** Run rival-team blind rebuild shake-offs (C1), acoustic-bypass stress tests (C2), or GP rounds 5–12 (C3).  
* **Week 4 — Lightweighting Redesign & Engineering Review:** Finalize 2-page aerospace decision memos and run live class shake-off demonstrations.  
* **Instructor Station BOM (\~\$65/station):** 1x Dayton `BST-1` or `TT25-8` shaker, 1x `TPA3116` 50W mono/stereo mini amp \+ 19V laptop power brick, 1x 3.5mm-to-USB audio cable, 2x `ADXL345`/`MPU6050`/`ADXL355` breakout boards \+ Pi Pico, shop aluminum bar stock \+ 1/4" clevis pins, bolts, and rubber grommets.

