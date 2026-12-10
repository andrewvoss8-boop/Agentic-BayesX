# **BayesX Experimental Proposals & Project Matrix (Spring 2027\)**

McCallie School × Purdue Predictive Science Lab (PSL) × Aerospace Industry Collaborations \| Lead Researcher: Andrew Voss \| Updated: December 2026

# **How to Use This Document (For Research Assistants & Engineering Students)**

Welcome\! Our research asks a practical aerospace engineering question: When a rocket or spacecraft structure vibrates, how can we combine an imperfect computer model (Finite Element Model, or FEM) with a small number of physical sensor measurements to make honest, safe, and lightweight design decisions—especially after bolts are loosened and reassembled?

If you are meeting with Mr. Voss to pick your spring project:

* Skim **Section 1** to see the four big engineering goals and how a benchtop test mimics a real rocket primary and secondary structure.  
* Review the **Master Experimental Matrix in Section 2** to compare timelines, equipment, and difficulty.  
* Read **Proposals 4, 5, and 6** first (designed specifically for student researchers and Advanced Engineering teams), and skim **Proposals 1–3** to see how your experiment connects directly to the graduate and aerospace industry research program.

# **1\. Research Goals, Test Articles & Equipment Avenues**

## **Four Distinct Research Goals (Why One Experiment Cannot Do Everything at Once)**

* **Goal Track A — Interface Load, Force/Response Limiting & Rebuild Risk (NASA-HDBK-7004C / Substructuring):** Predict the dynamic force passing through a bolted joint after disassembly/reassembly or mounting onto a new host structure, producing calibrated 90%–95% upper load bounds that avoid both dangerous under-prediction (where traditional FEM \+ 6 dB fails near structural notches) and wasteful 10x mass over-design.  
* **Goal Track B — "Scan \+ Scrappy Tap to Agentic Correlated FEM" (Autonomous Model-Form Learning):** Go from a rapid 3D surface scan (capturing real panel warpage and gusset geometry) plus a 10-minute tap/camera test to an automatically corrected dynamic FEM, using resolvent sensitivity gradients and Bayesian stacking so AI agents fix real modeling errors (joint spider footprints, shell bending stiffness, warpage) without overfitting.  
* **Goal Track C — Deleting Over-Conservative Stiffness Specs via Isolator Roll-Off (Tray Lightweighting):** Prove experimentally and probabilistically when strut isolation and joint damping allow aerospace teams to delete rigid "first solo-tray mode above 250 Hz" rules, unlocking 25%–35% mass savings while clearing multi-point rocking and acoustic bypass risks.  
* **Goal Track D — Bayesian Design Optimization of Architected Isolators (Metastructures / Hyperstructures):** Use Gaussian Process Bayesian Optimization to tune 3D-printed compliant/lattice clevis inserts that minimize both structural mass and transmitted vibration damage under fixed test budgets.

## **Test Article & "Primary Structure Equivalent" Choices**

* **Why a Modular Clevis / Rod-End Line-Tray Beats a Complex Isogrid Machining Job:** A flat or channel aluminum line-tray carrying a movable dummy mass (2–5 kg) on 2 to 6 struts with aerospace clevises, spherical rod-ends, and swappable rigid/elastomeric bushings puts 80%+ of the uncertainty where real aerospace models fail (joints and local panel flex), costs very little to fabricate in the McCallie shop, and unbolts/reassembles in 3 minutes for true build-to-build scatter testing.  
* **What Acts as the "Primary Structure" for the Tray?** Never bolt a 7004C or interface-load rig directly to a rigid steel table—infinite base impedance erases the coupled frequency shift and force-limiting notch. Use one of three compliant primary-structure surrogates:  
  * **Compliant Backing Plate ("Tank-Wall / Ring-Frame Surrogate" — Recommended):** A 3–5 mm (1/8" to 3/16") 6061-T6 aluminum skin bolted into a rectangular 80/20 aluminum extrusion frame on soft rubber feet. Weighs under 12 lb, travels easily in a car trunk, creates clean coupled apparent-mass notches (60–220 Hz), and lets us swap skin thickness (1/8" vs. 1/4") to test configuration transfer across two different primary structures.  
  * **Free-Free Bungee-Suspended Aluminum Box-Beam ("Zero-BC-Error Surrogate"):** A 1.2 m aluminum beam hung on soft bungees with the clevis tray bolted onto it. Because a free-free beam FEM is accurate to better than 0.5%, 100% of remaining model error is isolated to the clevis joints and tray.  
  * **McCallie Propulsion Lab (MPL) Stand as Host Primary:** Clamp an adapter plate to an accessible frame member or blast-shield mount on the blue MPL stand and attach the removable clevis tray during non-firing windows. Great for realistic messy multi-mode boundary impedance, though access must work around propulsion testing and MPL's existing static tank weigh-cells cannot measure high-frequency modal taps without added dynamic sensors.

## **Four Equipment Avenues**

* **Optical \+ 3D Scan Stack (\$0–\$350, In-House):** Smartphone at 240 fps (valid to \~70 Hz) or monochrome USB3 global-shutter machine-vision camera at 400–1,000 fps (\~\$120–\$300, valid to 200–400 Hz with sub-pixel tracking down to 2–5 micrometers) paired with a structured-light 3D geometry scanner. Zero sensor mass-loading and 30–50 virtual sensors per shot; needs one force or strain reference for absolute load units.  
* **Donor IEPE Dynamic Strain & Impact Stack (\~\$450 DAQ \+ Donated Sensors, In-House):** PCB Model 740B02 piezoelectric dynamic strain sensors (50 mV/microstrain, superglue mount on struts/clevises, direct axial/bending load-path measurement) \+ 1 IEPE modal hammer \+ 2 IEPE accelerometers powered by a 24-bit IEPE Raspberry Pi HAT (Digilent MCC 172, \~\$450). Gives laboratory-grade complex FRFs and direct strut force on McCallie's schedule.  
* **Vanderbilt LASIR 2-Day Benchmark Sprint (Travel Cost Only, Partnership):** Fabricate the portable Clevis Tray \+ Compliant Backing Plate in Chattanooga and run a focused 2-day campaign in Nashville using LASIR's 3D Scanning Laser Doppler Vibrometer (SLDV), modal shaker, impedance head, and multi-channel IEPE DAQ, pairing LASIR's experimental capabilities with Vanderbilt's Kennedy-O'Hagan Bayesian model-validation expertise (Prof. Sankaran Mahadevan / Prof. Douglas Adams lineage).  
* **Classroom Desktop Tactile Shaker Rig (\~\$65/table, In-House):** Dayton Audio TT25-8 or BST-1 tactile bass shaker \+ 50W mini amplifier driven from Python sine/random-PSD scripts \+ \$10 MEMS accelerometers and 240 fps phone cameras.

# **2\. Master Matrix of Experimental Proposals**

| ID & Proposal Title | Primary Owner | Goal Track | Test Article & Primary Structure | Equipment Avenue | Time & Cost Estimate | Key Pros | Key Cons / Risks |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **P1. Rebuild-Aware Bayesian Interface Load & 7004C Notch Qualification** | Andrew (Master's Core) | Track A (Interface Loads & Risk) | Clevis/Rod-End Line-Tray on Compliant 80/20 \+ Al Skin Panel (swappable 1/8" & 1/4" skins) | Donor 740B02 \+ MCC 172 Pi DAQ, OR 2-Day LASIR Sprint | Andrew: 45–60 hrs; Cost: \$450–\$600 (with sensor loan/donation) | Directly answers BayesX handoff question; proves calibration across real teardowns & config changes; strongest thesis \+ industry loads anchor | Requires force-calibrated hammer \+ dynamic strain/load sensor; blocked until donor/LASIR gear is secured |
| **P2. "Scan-and-Tap" Agentic Dynamic FEM Correlation via Resolvent Gradients** | Andrew (Purdue PSL / SciML) | Track B (Autonomous FEM Updating) | Deliberately Warped Clevis Tray OR MPL Stand Valve/Shield Appendage | 3D Scanner \+ \$150–\$300 Global-Shutter Camera \+ 1 Hammer/740B02 ref (or LASIR SLDV) | Andrew: 40–55 hrs; Cost: \$150–\$450 | Directly extends July model-form breakthrough; tests resolvent gradients \+ Bayesian stacking so agent beats random search; high Bilionis interest | Heavy coding/math lift; MPL stand cannot be torn down repeatedly; optical SNR drops above \~350 Hz |
| **P3. Deleting the 250+ Hz Solo-Tray Rule via Probabilistic Isolator Roll-Off** | Andrew \+ Adv. Eng. Cohort | Track C (Lightweighting & Spec Reform) | Paired Thick (\>250 Hz) vs. Thin (\~115 Hz) Line-Trays on Rigid vs. Elastomeric Clevis Struts \+ Compliant Base | Desktop Tactile Shaker (\$65) \+ Global-Shutter Camera / MEMS / 740B02 | Andrew: 20–30 hrs; Class: 4–6 wks; Cost: \$100–\$250 | Immediate high-value story for February aerospace partner visit; tangible 30% mass savings; bridges graduate research and classroom lab | Must test multi-point rocking and acoustic-bypass risk analytically so results are not dismissed as 1-DOF oversimplification |
| **P4. Optical Goal-Oriented Sensor Placement Across a Reassembled Clevis Beam** | 1-on-1 Research Assistant (ISEF Fair) | Track A/B (Student-Scoped VOI & Rebuilds) | Cantilever / Clevis-Bolted Beam Strip with Hidden Target Dot & Rebuilt Clamp/Bolt Preload | 240 fps Phone (off-campus practice) \-\> \$150 Global-Shutter Camera (Feb McCallie blind trials) | Student: 35–50 hrs (incl. 6-wk study/prep); Andrew: 8–10 hrs; Cost: \<\$150 | 100% student-owned physical experiment; travels in carry-on for 6-wk off-campus period; zero DAQ bottleneck; compelling science-fair blind test | Tight February window after the off-campus period, before March 2027 regional fair; measures displacement/curvature rather than direct force |
| **P5. The Clevis Rebuild Margin & Lightweighting Tournament** | Spring Adv. Engineering Class | Track A/C (Education & Risk Decisions) | Student-Built 2-Piece Bolted Clevis Brackets \+ Fragile Payload Indicator | \$65 Tactile Bass Shaker \+ 240 fps Phones \+ \$10 MEMS Accels \+ Python Sheet | Class: 3–4 wks (in-class labs); Andrew: 8–10 hrs prep; Cost: \~\$200 total | High student engagement; teaches rebuild scatter vs. repeat-hit noise viscerally; reuses Orion interval-score math | Low precision sensors; classroom educational deliverable rather than publishable research dataset |
| **P6. Bayesian Optimization of 3D-Printed Architected Clevis Isolators** | Student Elective / Doehring Bridge | Track D (AM Design & BOED) | Bambu-Printed Lattice/Compliant Clevis Inserts on Line-Tray | Bambu 3D Printer \+ \$65 Tactile Shaker \+ MEMS Accels | Student(s): 30–40 hrs; Andrew: 6–8 hrs; Cost: \<\$100 | Builds directly on Andrew's Spring AM I-beam GP/BOED module; fun CAD-print-shake loop; connects to Doehring hyperstructures | Diverges from core StatFEM model-updating thesis if Andrew runs it himself—keep strictly student-driven |

# **3\. Full Experimental Proposals (StatFEM Digital Twin Template)**

## **Proposal 1: Rebuild-Aware Bayesian Interface Load & 7004C Notch Qualification on a Clevis Line-Tray**

*(Owner: Andrew Voss — Core Master's & Aerospace Loads Flagship \| Goal Track A)*

**Framing.** Traditional aerospace qualification applies fixed margins like FEM \+ 6 dB on a rigid shaker table, over-testing hardware at structural resonances by 5x–10x while going completely blind at anti-resonance notches and across physical bolt reassemblies. In our ShockSat and Orion studies, FEM \+ 6 dB under-covered held-out shear drives (71%–87%), and intervals trained on bolt retightening missed 4 of 4 rebuilt resonant frequencies. Taking dynamic Bayesian substructuring onto the track means proving—under a hash-sealed blind protocol—that we can predict the actual strut interface load and force-limiting notch on a newly reassembled clevis tray mounted to a different compliant primary structure.

**1\. What is the big problem / need?**

* Secondary aerospace structures (avionics and propulsion line trays) fail at their bolted clevis/rod-end mounts or over-penalize vehicle mass because interface stiffness, damping, and preload shift every time hardware is unbolted and reinstalled.  
* Standard modal updating tunes frequencies on one build and ignores both model-form discrepancy and installation-to-installation scatter.  
* Analysts rarely have force transducers at every foot in flight; they need sparse pre-test measurements to bound interface strut forces and set safe response/force limits.

**2\. What awesomeness happens if we solve it?**

* Loads engineers get a plug-and-play Bayesian CMS/FBS workflow that outputs honest 95% interface-load bounds across real hardware rebuilds and mounting changes—catching under-predicted notches while trimming redundant deterministic margin stack-ups.  
* Produces the definitive prospective hardware validation required to close the BayesX Master's thesis and co-author an aerospace benchmark paper.

**3\. What other people have done & Knowledge gaps**

* Published StatFEM digital twins (Girolami, Febrianto et al.) stay in static/quasi-static regimes on a single unchanged structure.  
* DLR AIRMOD and Orion characterized bolted rebuild scatter, and NASA-HDBK-7004C / Scharton established semi-empirical force limiting, while Sankaran Mahadevan's group established KOH discrepancy priors and component-to-system roll-up validation.  
* **The Gap:** Nobody has tested an equal-budget, blind head-to-head comparison between a conventional analyst (CMS/FBS \+ standard margin) and a hierarchical discrepancy-aware Bayesian twin predicting **direct dynamic strut force across both complete joint rebuilds and a swapped compliant primary structure**.

**4\. Objective**  
Build a modular 4-strut clevis/rod-end line-tray mounted to a swappable compliant aluminum backing panel, calibrate on Build Set A (Skin 1: 1/8" Al), and blindly predict peak dynamic strut axial/bending load and 7004C notch depth across 8 independent teardowns/rebuilds and a changed primary panel (Skin 2: 1/4" Al), scoring worst under-prediction, 90% empirical coverage, interval width, and analyst hours.

**5\. Approach**

* **Framework:** Craig-Bampton CMS / Frequency-Based Substructuring backbone \+ hierarchical Bayesian joint stiffness/damping priors across builds \+ impedance-domain / variance-stabilized output discrepancy (preventing symmetry-zero dB blow-ups).  
* **Experiment & Primary Structure:** Shop-built aluminum line-tray \+ 3 kg movable payload \+ 4 clevis/spherical rod-end struts bolted to an 80/20-framed 1/8" compliant aluminum backing plate (swapped to 1/4" plate for configuration-transfer holdout). Test at two excitation levels to track frictional micro-slip.  
* **Equipment Avenue:** Two PCB 740B02 dynamic strain sensors superglued directly to opposing strut necks (calibrated axially/flexurally via static dead-weights and rigid-band m·a check) \+ 2 reference accelerometers \+ modal hammer into a Digilent MCC 172 Pi DAQ—**or** executed in a 2-day sprint at Vanderbilt LASIR using their shaker, impedance head, and 3D laser vibrometer.  
* **Code & Validation:** Hash-sealed predict-then-score harness from BayesX; strict separation of hit-to-hit repeatability, rebuild scatter, and primary-structure swap.

**6\. Pros, Cons & Resource Fit**

* **Pros:** Highest scientific credibility; directly resolves every open gate in HANDOFF.md; ideal centerpiece for a LASIR/Mahadevan collaboration and Purdue Master's defense.  
* **Cons:** Requires securing either donated/loaned IEPE sensors \+ \$450 Pi DAQ or scheduling 2 days in Nashville at LASIR; moderate shop fabrication (\~10–12 hrs).

## **Proposal 2: "Scan-and-Tap" Agentic Dynamic FEM Correlation via Resolvent Gradients & Bayesian Stacking**

*(Owner: Andrew Voss — Purdue PSL / Autonomous Engineering Flagship \| Goal Track B)*

**Framing.** Every structural dynamicist dreams of scanning a piece of hardware, tapping it for ten minutes, and letting an AI agent hand back a correlated dynamic FEM with honest uncertainty bounds. In our July ShockSat studies, unlocking genuine model-form edits (shell bending/shear formulation, RBE2-to-RBE3 bolt footprints, panel warpage, mesh density) beat the baseline by up to 5.9x standard error—yet the LLM agent still tied random search because near-degenerate mode clusters scrambled eigenvector sensitivities and 4-fold selection noise caused winner's curse. This experiment replaces blind agent guessing with exact resolvent-gradient compasses and Bayesian model stacking on real scanned hardware.

**1\. What is the big problem / need?**

* As-built aerospace hardware differs from CAD: thin panels warp by 0.5–2 mm during clamping/welding (shifting drumhead modes 15%–40%), bolted gussets act stiffer/softer than idealized RBE2 spiders, and manual FEM correlation takes weeks of analyst trial-and-error.  
* Current FEA coding agents (MechAgents, ALL-FEM) write valid solver syntax but fail on unseen dynamic transfer functions because they optimize visible calibration scores without physical gradient guidance.

**2\. What awesomeness happens if we solve it?**

* Demonstrates the first agentic FEM-remodeling workflow that **provably beats equal-budget random search and property-only updating** on held-out dynamic transfer curves, cutting correlation time from weeks to hours.  
* Directly hits Dr. Bilionis's core Predictive Science Lab vision (autonomous SciML \+ physics-informed AI) and makes an outstanding Data-Centric Engineering paper and Substack centerpiece.

**3\. What other people have done & Knowledge gaps**

* CADAgentBench (Dec 2026\) showed agents overfit visible checks and fail hidden loads; our July ShockSat modelform\_pilot proved model-form operators move held-out FRFs while LLM intuition alone ties random search.  
* **The Gap:** Pairing **3D as-built surface scanning \+ high-speed optical full-field mode shapes** with **complex resolvent adjoint sensitivities** (smooth across degenerate mode clusters) and **leave-one-drive-out Bayesian stacking** (eliminating single-winner selection noise).

**4\. Objective**  
Take an imperfectly modeled hardware assembly—either the MPL stand's 80/20 valve-cage & 1.7 mm shield (where deterministic tuning stalled at an 11.4 Hz model-form floor) or a deliberately shimmed/warped clevis tray—ingest a 3D surface scan and dense optical tap responses, and test whether a resolvent-guided agentic ensemble beats random search, untouched CAD FEM, and human property tuning on sealed cross-drive predictions.

**5\. Approach**

* **Framework:** Differentiate the window-matched complex resolvent Z(ω)⁻¹ directly with respect to candidate model-form operators (RBE2-\>RBE3 footprint radius, shell bending/thickness, scanned camber/warpage field, joint offset) to pre-screen 500+ edits without full eigensolves; combine top candidates via Bayesian predictive stacking rather than winner-take-all.  
* **Experiment & Equipment Avenue:** Structured-light 3D scan of as-built geometry \+ monochrome global-shutter USB3 camera (400–1,000 fps) tracking 40+ high-contrast fiducial dots during modal hammer taps (plus 1 accelerometer/740B02 reference). No Dewesoft required.  
* **Data & Validation:** 3-tier split (training drives \-\> Thresholdout-guarded dev budget \-\> hash-sealed vault drive/location). Include a "faulty sensor / healthy FEM" negative control as proposed in research-brief.md.

**6\. Pros, Cons & Resource Fit**

* **Pros:** Lowest hardware cost (\$150–\$350 camera \+ existing MPL stand or shop tray); directly answers why agentic remeshing tied random search in July; zero dependency on external lab schedules if run in-house.  
* **Cons:** High mathematical/software sophistication (too advanced for high-school students to code alone, though great for Andrew \+ Claude Code/Codex); optical tracking rolls off above \~350–400 Hz as displacement shrinks as 1/ω².

## **Proposal 3: Deleting the 250+ Hz Solo-Tray Stiffness Rule via Probabilistic Isolator Roll-Off**

*(Owner: Andrew Voss \+ Advanced Engineering Cohort — Aerospace Partner Value Bridge \| Goal Track C)*

**Framing.** Aerospace programs routinely impose a blunt rule: *"The first non-integrated mode of every avionics or line tray must exceed 250 Hz."* That rule exists to make deterministic coupled-loads bookkeeping easy, not because a 120 Hz tray actually breaks when mounted on damped strut isolators. Proving when isolator roll-off makes solo-tray flex damage-negligible—and mapping the exact boundary where multi-point rocking or direct acoustic forcing violates that shortcut—can strip 25%–35% of structural mass out of secondary brackets immediately.

**1\. What is the big problem / need?**

* Pushing a cantilevered or strut-mounted tray from 120 Hz to 250+ Hz requires more than 4x the bending stiffness, forcing thick skins, tall ribs, or heavy machined isogrids.  
* Dynamicists hesitate to waive the 250 Hz rule because isolator stiffness/damping varies by ±30% across temperature, preload, and amplitude, and 1-DOF isolator intuition misses 6-DOF hexapod rocking modes and direct acoustic panel excitation.

**2\. What awesomeness happens if we solve it?**

* Delivers a concrete, quantitative **Decision Tree for Stiffness-Rule Waivers**: given isolator corner frequency, loss factor priors, and acoustic-to-structural forcing ratio, outputs the 95% cumulative fatigue/load damage ratio of a lightweighted tray versus a heavy 250+ Hz baseline, plus a 15-minute installed tap check to clear the part.

**3\. What other people have done & Knowledge gaps**

* Standard isolator transmissibility is textbook 1-DOF mechanics, and our June buffet-dome and 7004C multi-point studies showed how 6-DOF strut rocking (182–290 Hz) and panel pressure alter secondary loads.  
* **The Gap:** Combining physical paired testing (heavy \>250 Hz tray vs. lightweight \~115 Hz tray on swappable rigid vs. elastomeric clevis bushings) with Bayesian propagation of isolator scatter to fatigue/damage exceedance.

**4\. Objective**  
Demonstrate experimentally on a base-driven compliant fixture—and computationally on our 6-strut hexapod tray model—that replacing rigid clevis bushings with characterized elastomeric isolators allows a 30%+ lighter (\~115 Hz) tray to achieve lower 95%-credible payload acceleration and strut-root strain damage than a heavy (\>250 Hz) hard-mounted baseline, while identifying the rocking-mode and acoustic-bypass failure cliffs.

**5\. Approach**

* **Framework:** Parametric 6-DOF coupled tray-isolator-base model with lognormal priors on isolator stiffness/damping scatter; damage metric \= Miles/Dirlik fatigue damage index on payload and clevis strain.  
* **Experiment & Equipment:** Two flat aluminum trays of identical footprint (one thick/ribbed \>250 Hz, one thin lightweighted \~115 Hz) mounted via clevises (rigid metal bushings vs. Sorbothane/neoprene grommet isolators) onto a base frame driven by a tactile shaker (band-limited random 20–400 Hz) \+ MEMS accelerometers and high-speed camera (plus acoustic loudspeaker bypass demo\!).

**6\. Pros, Cons & Resource Fit**

* **Pros:** Speaks directly to Relativity's exact lightweighting pain point before your February visit; cheap, fast to build, and visually dramatic for both executives and high-school engineering students.  
* **Cons:** Less focused on general StatFEM statistical theory; best positioned as an applied industry/classroom companion to Proposal 1 or 2 rather than replacing the Master's thesis method chapter.

## **Proposal 4: Optical Goal-Oriented Sensor Placement Across a Reassembled Clevis Beam ("The Hidden-Dot Hardware Duel")**

*(Owner: 1-on-1 Research Assistant — Chattanooga Regional Fair / ISEF Project \| Goal Track A/B Student Scope)*

**Framing.** When engineers test a rocket bracket, they can only afford a few sensors, yet the joint or component that might break sits somewhere else—and the bolts get taken apart before flight. In our Delft Diana 2 glider study, picking an extra sensor just because it moved a lot selected the tail tip and improved wing-root bending predictions by 0.00 dB\! This project brings that exact aerospace sensor-placement puzzle onto a physical jointed beam using high-speed video: **If you can uncover only ONE extra measurement location to predict motion/curvature at a hidden station—and the clevis joint is unbolted and rebuilt—where should that sensor go, and does Bayesian updating beat a standard single-curve fit?**

**1\. What is the big problem / need?**

* Putting sensors where motion is largest (like a free tip) often tells you nothing about whether deformation comes from **joint rotation at a loose clevis** versus **bending of the beam itself**.  
* Furthermore, calibrating on one clamp/bolt setup gives false confidence when the joint is disassembled and re-bolted.

**2\. What awesomeness happens if we solve it?**

* Gives a student researcher complete ownership of a real physical structural-dynamics experiment that proves *why* goal-oriented Bayesian sensor placement works—and quantifies how much uncertainty survives joint reassembly.

**3\. What other people have done & Knowledge gaps**

* Graduate optimal sensor placement (Papadimitriou; Attia, Alexanderian & Saibaba) uses Fisher information and goal-oriented covariance reduction, typically with expensive accelerometers on fixed structures.  
* **The Gap:** A transparent, camera-tracked physical test comparing (a) tip-only baseline, (b) "biggest-motion" extra sensor, (c) **goal-oriented Bayesian maximum-disagreement sensor**, tested prospectively across **fresh physical teardowns and re-torqued clevis/clamp builds**.

**4\. Objective**  
Using a cantilevered aluminum strip mounted through a removable clevis/bolted clamp with ink fiducial dots along its span, use practice releases and a two-parameter physics model (clamp rotational stiffness k\_θ \+ beam bending stiffness EI) to pre-select the optimal extra dot location, freeze predictions, and score hidden-station displacement/curvature error and 90% interval coverage across 10 fresh releases spanning multiple complete joint rebuilds.

**5\. Approach**

* **6-Week Travel Phase (Portable / Offline Ready):** Student takes an offline laptop bundle (Tracker video software, Python Jupyter notebook, 3-minute hidden-dot video, offline reading pack) plus a steel ruler, small C-clamp, millimeter scale, and 240 fps smartphone camera. Practices dot tracking, quantifies pixel noise σ\_e, codes the two-shape / rotational-spring Bayesian updater, and drafts the ISEF Research Plan (Forms 1, 1A, 1B).  
* **February McCallie Lab Phase (2–3 Lab Sessions):** Mount an aluminum beam in Mr. Voss's shop clevis/bolted fixture (upgraded optionally to the 400–1,000 fps global-shutter USB3 camera and torque-wrench rebuilds). Mr. Voss conceals the target dot reading on 10 fresh rebuild releases; student logs tip-only vs. extra-dot predictions before uncovering the answer key.

**6\. Pros, Cons & Resource Fit**

* **Pros:** Perfectly matched to a motivated high-school researcher's math/coding level, 6-week off-campus constraint (100% offline portable, zero DAQ hardware needed off campus), low mentor overhead (\~8–10 hrs total for Andrew), and airtight ISEF authorship integrity.  
* **Cons:** Tight February calendar upon return—ISEF pre-approval paperwork and practice tracking **must** happen in December/January so February is purely blind data collection and poster creation.

## **Proposal 5: The Clevis Rebuild Margin & Lightweighting Tournament**

*(Owner: Spring Advanced Engineering Class — 3–4 Week Course Module \| Goal Track A/C Education)*

**Framing.** Engineering students spend years solving textbook problems where boundary conditions are perfectly rigid, material properties are exact, and there is one right number in the back of the book. Real aerospace dynamics is the opposite: every time a technician unbolts and re-torques a clevis bracket, its resonant peak shifts. In this classroom tournament, student teams build a bolted two-piece clevis bracket, run three shake tests on a desktop shaker, and must submit a 90% upper vibration bound before their bracket is completely disassembled, rebuilt by a rival team, and shaken again.

**1\. What is the big problem / need?**

* Undergraduate and high-school engineers rarely experience epistemic vs. aleatory uncertainty, build-to-build joint scatter, or asymmetric risk penalties (under-predicting breaks the rocket; over-predicting wastes launch mass).

**2\. What awesomeness happens if we solve it?**

* Turns the Purdue/McCallie curricular deliverable from Slide 14 of the summer proposal into a turnkey, battle-tested classroom module (\~\$65/table) transferable straight to Purdue MechE modal testing courses.

**3\. What other people have done & Knowledge gaps**

* University vibration labs teach deterministic 1-DOF/2-DOF transfer functions on rigid fixtures, never tearing down joints to measure installation scatter or scoring probabilistic intervals.

**4\. Objective**  
Each 3-student team designs, assembles, and instruments a bolted clevis payload bracket on a Python-driven tactile shaker, calibrates a 2-parameter Bayesian Python workbook from 3 initial shakes \+ 2 practice rebuilds, and competes on a proper **Interval Score** (penalizing both narrow under-predictions and bloated safety margins) on a blind final reassembly—followed by a Week-4 isolator lightweighting round.

**5\. Approach**

* **Hardware per Table (\~\$65):** Dayton Audio BST-1 or TT25-8 tactile shaker bolted to a plywood/80-20 base, 50W mini class-D amp driven by laptop audio/Python (`sounddevice` swept-sine 20–250 Hz), two \$10 I2C/SPI MEMS accelerometers (base \+ payload tip) read via Arduino/Pi Pico, and 240 fps phone slow-mo.  
* **Scoring:** Use the exact BayesX Orion proper interval score: `Score = Interval_Width + 20 × Shortfall_Outside_Bounds`. Lowest score wins.

**6\. Pros, Cons & Resource Fit**

* **Pros:** Directly fulfills Andrew's highest-desired Slide 14 deliverable ("Purdue/McCallie curricular module"); low cost; zero reliance on Dewesoft or external partners; builds deep intuition across a whole class.  
* **Cons:** Requires 1 weekend/prep block to wire 3–4 tabletop shaker kits and pre-test the Python notebook so students spend lab time on physics and uncertainty rather than debugging serial ports.

## **Proposal 6: Bayesian Optimization of 3D-Printed Architected Clevis Isolators ("Mini-Hyperstructures")**

*(Owner: Advanced Student Elective / Independent Study \| Goal Track D)*

**Framing.** What if the clevis joint or strut insert itself is an architected 3D-printed metastructure tuned to filter out damaging vibration frequencies at minimum mass? Testing every lattice geometry in finite elements or on a shaker takes forever—making it a natural playground for Gaussian Process Bayesian Optimization (the exact method from Mr. Voss's Spring additively manufactured I-beam project).

**1\. What is the big problem / need?**

* 3D-printed compliant and lattice isolators have huge design spaces (strut wall thickness, cell angle, Shore hardness/TPU infill) and high print-to-print damping variability that standard linear FEM predicts poorly.

**2\. What awesomeness happens if we solve it?**

* Connects PSL-style Bayesian Optimal Experimental Design (GP surrogates \+ Expected Improvement) with rapid Bambu 3D printing and desktop vibration testing—creating a clean student bridge to Todd Doehring's hyperstructures theme without pulling Andrew away from his core StatFEM thesis.

**3\. What other people have done & Knowledge gaps**

* Metastructure vibration papers optimize deterministic unit cells in FEA assuming known linear damping, ignoring real print-to-print hysteresis and multi-objective mass-vs-transmissibility tradeoffs.

**4\. Objective**  
Parameterize a 3D-printable TPU/PETG compliant clevis insert with 3 geometric knobs (e.g., flexure thickness, arch angle, infill density), run an active-learning loop of 12–15 print-and-shake experiments guided by a Gaussian Process surrogate on the desktop tactile shaker, and beat a solid-bushing baseline on transmitted 20–250 Hz payload GRMS per gram of isolator mass.

**5\. Approach**

* **Hardware & Code:** Bambu Lab 3D printer \+ Proposal 5's \$65 tactile shaker & dual MEMS accelerometers \+ a 50-line BoTorch / scikit-learn GP optimization notebook adapted from Andrew's Spring I-beam virtual lab.

**6\. Pros, Cons & Resource Fit**

* **Pros:** Super accessible for CAD/3D-printing-oriented students; leverages equipment McCallie already owns; zero dependency on high-end DAQs.  
* **Cons:** Do **not** make this Andrew's primary Purdue thesis project—it shifts from StatFEM model updating back to black-box BOED, which creates scope drift if not kept strictly as a student elective.

# **4\. Recommended Portfolio Strategy ("One Rig, Zero Scope Drift")**

To protect mentor bandwidth while hitting Purdue PSL, Relativity, LASIR, and McCallie student goals simultaneously:

1. **For the RA (1-on-1 Research Assistant — Start This Week):** Launch **Proposal 4** (or **Proposal 6** if the RA prefers CAD/3D printing) using the dedicated RA brief so the RA begins a 6-week off-campus period with an offline laptop bundle (Tracker, Python/Jupyter, videos, PDFs) and ISEF pre-approval plan, returning in February for 10 blind rebuild trials.  
2. **For Andrew's Master's & Vanderbilt LASIR / Donor Outreach (January–April):** Build **one portable 4-Strut Modular Clevis Line-Tray \+ Swappable 1/8" & 1/4" 80/20 Compliant Aluminum Backing Panel**. Use a 2-day sprint at Vanderbilt LASIR (reconnecting with former Purdue undergrad advisor Prof. Doug Adams and Prof. Sankaran Mahadevan) or donated/loaned PCB `740B02` dynamic strain sensors \+ a \$450 MCC 172 Pi DAQ to execute **Proposal 1** (Rebuild-Aware Interface Load & 7004C Qualification) while capturing 3D-scan \+ global-shutter optical frames on the *same* setup for **Proposal 2** (Resolvent-Gradient Agentic Correlation).  
3. **For Spring Advanced Engineering & February Relativity Visit:** Build 3–4 tabletop `$65` tactile shaker stations using the dedicated Advanced Engineering course doc to run **Proposal 5** (Clevis Rebuild Tournament) and **Proposal 3** (Deleting the 250+ Hz Solo-Tray Rule), walking into Relativity in February with both analytical hexapod roll-off curves and physical hardware proof.