# **BayesX Research Program & RA Experimental Proposals (Spring 2027\)**

**McCallie School × Purdue Predictive Science Lab (PSL) × Aerospace Industry Collaborations**  
**Lead Researcher:** Andrew Voss — **Research Assistant:** student RA — **Updated:** December 2026

# **Welcome & How to Read This Brief**

Our research investigates a practical aerospace structural-dynamics question: **When a rocket or spacecraft structure vibrates, how can we fuse an imperfect Finite Element Model (FEM) with a handful of physical measurements to predict loads and motion at unmeasured locations—and stay calibrated after a bolted joint is disassembled and rebuilt?**

For our first research meeting:

1. Read **Section 1** to see our three research tracks, the clevis test hardware, and our sensing stacks.  
2. Compare **RA-1** and **RA-2** in the **Section 2 Matrix** (your two primary hands-on project options) alongside **GRAD-1** and **GRAD-2** (the graduate research tracks your work connects to).  
3. Review the full **Section 3 Proposals** and **Section 4 Timeline** so we can lock your research plan and offline travel kit before the 6-week off-campus period.

# **1\. Research Architecture, Test Articles & Sensing Stacks**

## **Three Research Goal Tracks**

* **Track A — Rebuild-Aware Interface Loads & 7004C Notch Qualification:** Predict dynamic forces passing through bolted clevis/rod-end struts across complete teardowns/rebuilds and swapped primary structures, replacing non-rigorous `FEM + 6 dB` rules (which miss structural notches) and 10x deterministic margin stack-ups with calibrated 90%–95% Bayesian bounds.  
* **Track B — "Scan-and-Tap" Agentic Dynamic FEM Correlation:** Move from a rapid 3D surface scan (capturing real panel warpage and joint geometry) plus a short tap/camera test to an automatically updated dynamic FEM using complex resolvent gradients and Bayesian model stacking so AI modeling agents beat random search without overfitting.  
* **Track C — Goal-Oriented Sensor Placement & Architected Joint Design (RA Core):** Determine mathematically and experimentally *which single extra sensor location* best separates joint compliance from structural bending across rebuilds—or actively optimize 3D-printed compliant clevis inserts using Gaussian Process surrogates.

## **Test Articles & "Primary Structure" Surrogates**

* **Secondary Test Articles:** (1) A **Clevis-Bolted Cantilever Beam Strip** with high-contrast fiducial ink dots for optical tracking, and (2) a **Modular 4-Strut Clevis / Spherical Rod-End Aluminum Line-Tray** carrying a 2–5 kg movable payload. Both unbolt and reassemble in under 3 minutes so we can measure genuine build-to-build scatter rather than single-build repeat noise.  
* **Compliant Primary-Structure Surrogates (Why We Avoid a Rigid Table):** Bolting a test article to a heavy steel table gives infinite base impedance and erases real coupled dynamics and force-limiting notches. Instead we use:  
  1. **Swappable Skin-on-Frame Backing Panel (Recommended):** A 1/8" (3.2 mm) 6061-T6 aluminum skin bolted to an 80/20 extrusion frame on soft rubber feet (\<12 lb, car-trunk portable). Swapping the 1/8" skin for a 1/4" skin creates a true configuration-transfer holdout across two primary structures.  
  2. **Free-Free Bungee-Suspended Box Beam:** A 1.2 m aluminum tube hung on soft bungees (\<0.5% free-free beam FEM error, isolating 100% of discrepancy to the clevis joint).  
  3. **MPL Propulsion Stand Frame Adapter:** A clamp-on adapter plate mounting the removable clevis tray to the blue MPL stand during quiet windows for realistic multi-mode host impedance.

## **Research Equipment Avenues**

* **Optical Vibrometry \+ 3D Geometry Scan (\$0–\$350, In-House & Travel-Ready):** 240 fps smartphone video (valid to \~70 Hz for portable practice) upgraded in the McCallie lab to a 400–1,000 fps monochrome global-shutter USB3 camera (sub-pixel tracking to 2–5 micrometers, 30–50 virtual sensors with zero mass-loading) plus structured-light 3D warpage scanning.  
* **IEPE Dynamic Strain & Impact Stack (\~\$450 Pi DAQ \+ Donated/Loaned Sensors):** Superglue-mounted PCB Model 740B02 piezoelectric dynamic strain sensors (50 mV/microstrain direct strut load-path sensing) \+ IEPE modal hammer \+ reference accelerometers on a 24-bit Digilent MCC 172 Raspberry Pi HAT.  
* **Vanderbilt LASIR 2-Day Benchmark Sprint (Nashville Partnership):** Portable clevis tray tested on LASIR's 3D Scanning Laser Doppler Vibrometer (SLDV), modal shaker, and impedance head, connecting with Vanderbilt's Kennedy–O'Hagan Bayesian model-validation and structural dynamics heritage (Prof. Douglas Adams and Prof. Sankaran Mahadevan).

# **2\. Research Proposal Comparison Matrix**

| ID & Proposal Title | Owner & Role | Goal Track | Hardware & Primary Structure | Sensing Stack | Time Estimate | Key Pros | Key Cons / Risks |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **RA-1. Optical Goal-Oriented Sensor Placement on a Rebuilt Clevis Beam** | **RA (Primary Option A — Recommended)** | Track C / A (VOI & Joint Rebuilds) | Aluminum beam strip in removable clevis/bolted clamp with hidden target dot | 240 fps phone (6-wk travel prep) → 400–1,000 fps USB3 camera (Feb lab) | RA: 35–45 hrs; Andrew: 8–10 hrs | 100% portable for 6-wk off-campus period; zero DAQ blocker; clean blind science-fair test directly mirroring spacecraft sensor placement | Tight February window after the off-campus period, before March 2027 regional fair; measures displacement/curvature rather than direct force |
| **RA-2. Bayesian Optimization of 3D-Printed Architected Clevis Isolators** | **RA (Primary Option B — CAD/AM Focus)** | Track C (AM Metastructures & BOED) | Bambu-printed TPU/PETG compliant clevis inserts on bolted bracket | Bambu 3D printer \+ desktop tactile shaker \+ dual MEMS / optical tracking | RA: 35–45 hrs; Andrew: 6–8 hrs | Great if you prefer CAD, 3D printing, and active-learning Python code; builds on PSL Spring GP optimization workflow | Physical printing/shaking happens in Feb lab (Jan travel phase focuses on GP code & CAD parameterization) |
| **GRAD-1. Rebuild-Aware Bayesian Interface Load & 7004C Qualification** | **Andrew (Master's Core; RA optional co-test)** | Track A (Interface Force & Risk) | 4-strut clevis/rod-end line-tray on swappable 1/8" & 1/4" 80/20 Al backing panels | PCB 740B02 dynamic strain \+ hammer/accels on Pi DAQ, OR 2-day LASIR sprint | Andrew: 45–60 hrs | Directly resolves BayesX handoff question in physical force units across teardowns & primary-panel swap; top thesis/LASIR anchor | Dependent on securing donor/loaned IEPE sensors or scheduling 2-day Vanderbilt LASIR window |
| **GRAD-2. "Scan-and-Tap" Agentic Dynamic FEM Correlation** | **Andrew (PSL SciML Core; RA optical overlap)** | Track B (Autonomous Model-Form FEM) | Deliberately warped clevis tray OR MPL stand 80/20 valve cage & 1.7 mm shield | 3D surface scanner \+ global-shutter USB3 camera \+ 1 force/strain reference | Andrew: 40–55 hrs | Extends July model-form breakthrough; tests resolvent gradients \+ Bayesian stacking so AI agent beats random search | Heavy graduate math/code lift; optical displacement SNR drops above \~350–400 Hz |

# **3\. Full Experimental Proposals (StatFEM Digital Twin Template)**

## **Proposal RA-1: Optical Goal-Oriented Sensor Placement Across a Reassembled Clevis Beam ("The Hidden-Dot Hardware Duel")**

*(Primary Owner: RA — Regional Science Fair / ISEF Flagship)*

**Framing.** Aerospace teams can only place sensors at a few accessible locations, yet the bracket or joint that might fail sits somewhere else—and gets unbolted before flight. In our Delft Diana 2 glider benchmark, an automated rule picked the sensor with the largest independent motion (the horizontal tail tip) and improved wing-root bending predictions by 0.00 dB. This project tests the real physical puzzle on a jointed beam using high-speed video: **If you can uncover only ONE extra dot along a vibrating clevis-mounted beam to predict motion at a taped-over target station across fresh bolt rebuilds, where should that dot go, and does Bayesian updating beat a single deterministic curve?**

**1\. Big Problem / Need:** Tip motion alone cannot tell whether deflection comes from **joint rotation inside a compliant clevis (k\_θ)** or **flexural bending of the beam (EI)**. Moreover, uncertainty measured on repeated taps of a single clamp setup severely under-predicts the scatter of unbolting and reassembling the joint.

**2\. What Awesomeness Happens:** Proves experimentally on real rebuilt hardware that goal-oriented Bayesian sensor placement (picking the coordinate where competing physical models disagree most relative to camera noise) beats naive "max-motion" placement and produces honest 90% prediction intervals.

**3\. Prior Work & Knowledge Gaps:** Optimal sensor placement (Papadimitriou; Attia et al.) is well developed mathematically, and Orion/AIRMOD studied bolted rebuilds with accelerometers, but transparent camera-tracked prospective comparisons across physical clevis teardowns remain rare and vivid.

**4\. Objective:** Calibrate pixel measurement noise σ\_e and a two-parameter beam-plus-rotational-spring model (k\_θ and EI) on practice clips, pre-register the optimal extra sensor dot before testing, and score paired prediction error (mm) and 90% interval coverage at a concealed target dot across 10 fresh releases spanning multiple complete clevis rebuilds.

**5\. Approach:**

* **Travel Phase (6 Weeks, 100% Offline):** Use a packed laptop bundle (Tracker video software, Jupyter/Python, 3-minute hidden-dot briefing video, MIT beam notes) plus a ruler, C-clamp, mm scale, and 240 fps phone camera to master sub-pixel tracking, code the 2-parameter grid Bayesian updater, and write the ISEF Research Plan (Forms 1, 1A, 1B).  
* **February Lab Phase (McCallie):** Mount an aluminum strip in our shop clevis fixture with torque-controlled bolt rebuilds and 400–1,000 fps global-shutter camera. Mr. Voss conceals the target dot on 10 fresh rebuild trials until tip-only and two-dot Bayesian predictions are logged.

**6\. Pros & Cons:** Zero hardware bottlenecks off campus; full student authorship; tight February execution window means paperwork and code must be ready before the February lab phase.

## **Proposal RA-2: Active-Learning Bayesian Optimization of 3D-Printed Architected Clevis Isolators**

*(Alternative Owner: RA — Best if Preferring CAD, 3D Printing & Machine Learning Optimization)*

**Framing.** Instead of bolting a rocket tray through rigid metal bushings and forcing the tray itself to be thick and heavy, what if the clevis insert is a 3D-printed architected flexure tuned to filter out damaging vibration? Because print-to-print damping and hysteresis are hard to simulate in linear FEA, Gaussian Process Bayesian Optimization can guide a physical print-and-shake loop in just 12–15 tests.

**1\. Big Problem / Need:** Lattice and compliant isolator design spaces have too many geometric knobs to brute-force physically, while standard FEA misses thermoplastic TPU/PETG damping.

**2\. What Awesomeness Happens:** Demonstrates an autonomous physical active-learning loop where a Gaussian Process surrogate picks each next 3D-printed clevis geometry to minimize transmitted 20–250 Hz payload vibration per gram of mass.

**3\. Prior Work & Knowledge Gaps:** Extends PSL's Spring additively manufactured I-beam Bayesian Optimization workflow from static stiffness to dynamic vibration isolation across reassembled joints.

**4\. Objective:** Parameterize a Bambu-printable clevis bushing with 3 geometric variables (wall thickness, arch angle, infill/material), run 12–15 active-learning shake trials against random/grid baselines, and measure vibration attenuation and print-to-print repeatability.

**5\. Approach:** January travel phase builds the parametric CAD script and Python Gaussian Process (Expected Improvement) notebook on synthetic landscapes; February lab phase prints batches on McCallie's Bambu printer and tests them on a Python-driven desktop tactile shaker with dual accelerometers.

**6\. Pros & Cons:** High hands-on CAD/maker appeal; requires reliable February shaker \+ printer turnaround.

## **Proposal GRAD-1: Rebuild-Aware Bayesian Interface Load & 7004C Notch Qualification on a Clevis Line-Tray**

*(Primary Owner: Andrew Voss — Master's Flagship; Optional Lab Co-Testing Role for the RA)*

**Framing.** In our ShockSat and Delft glider campaigns, `FEM + 6 dB` under-covered held-out shear drives (71%–87%) and failed catastrophically near model symmetry zeros, while Orion retightening intervals missed 4 of 4 rebuilt frequencies. This flagship experiment tests equal-budget conventional CMS/FBS updating against hierarchical Bayesian substructuring on direct strut interface loads across real teardowns and a swapped primary backing panel.

**1\. Big Problem / Need:** Launch-vehicle secondary brackets carry huge excess mass from stacked deterministic conservatism yet still risk test/flight failure at mispredicted interface notches and reassembled joints.

**2\. What Awesomeness Happens:** Delivers prospective, hash-sealed hardware proof that a rebuild-aware Bayesian CMS/FBS workflow bounds real dynamic strut forces and 7004C force-limiting notches across installations and host-panel swaps.

**3\. Prior Work & Knowledge Gaps:** Bridges Girolami's static StatFEM, NASA-HDBK-7004C force limiting, and Mahadevan's Bayesian roll-up validation on a multi-rebuild dynamic interface benchmark.

**4\. Objective:** Calibrate on a 4-strut clevis line-tray mounted to a 1/8" compliant aluminum backing panel (6–8 rebuilds at two force levels), freeze nominal and Bayesian models, and blindly score dynamic strut axial/bending load (via PCB 740B02 strain sensors) on untouched rebuilds and a stiffer 1/4" backing panel.

**5\. Approach:** Craig–Bampton / FBS reduced model \+ hierarchical joint stiffness/damping priors \+ variance-stabilized impedance discrepancy, executed in-house (740B02 \+ MCC 172 Pi DAQ) or during a 2-day Vanderbilt LASIR sprint.

**6\. Pros & Cons:** Strongest thesis and aerospace-partner validation; gated on sensor loan/donation or LASIR dates.

## **Proposal GRAD-2: "Scan-and-Tap" Agentic Dynamic FEM Correlation via Resolvent Gradients & Bayesian Stacking**

*(Primary Owner: Andrew Voss — Purdue PSL / SciML Track)*

**Framing.** Our July `modelform_pilot` proved that genuine model-form edits (shell bending/shear formulation, RBE2-to-RBE3 bolt footprints, panel warpage, mesh density) beat the ShockSat baseline by up to 5.9x SE—yet the LLM agent tied random search due to degenerate-mode eigenvector rotation and 4-drive winner's curse.

**1\. Big Problem / Need:** As-built sheet metal warps (0.5–2 mm camber shifts drumhead modes 15%–40%) and bolted spiders deviate from CAD, making manual dynamic FEM correlation slow and brittle.

**2\. What Awesomeness Happens:** Replaces blind agent trial-and-error with exact window-matched **complex resolvent adjoint gradients** (∂Z(ω)⁻¹ / ∂α\_m) to pre-screen 500+ model-form edits in seconds, paired with **leave-one-drive-out Bayesian stacking** to beat random search cleanly.

**3\. Prior Work & Knowledge Gaps:** Advances beyond syntax-only FEA agents (MechAgents, ALL-FEM, CADAgentBench) to gradient-informed model-form diagnosis on real hardware.

**4\. Objective & Approach:** Combine a structured-light 3D surface scan \+ 400–1,000 fps global-shutter optical dot tracking on the warped clevis tray (or MPL stand shield/valve cage) to benchmark resolvent-guided agentic remodeling against random search and property-only updating on sealed vault drives.

**5\. Pros & Cons:** Directly targets Dr. Bilionis's autonomous SciML mission at low hardware cost (\$150–\$350 camera); heavy graduate math/coding scope.  
