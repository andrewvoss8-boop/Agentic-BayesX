# Literature Review: Correlating Finite Element Models to Dynamic Test Data

Purpose: reference material for agents performing test-analysis correlation and model updating of existing FE models against new dynamic test data, particularly measured FRFs. Scope is linear structural dynamics; nonlinearity, damping identification, and uncertainty quantification are treated where they intersect the correlation workflow.

## 1. Framing and canonical sources

The field is anchored by three references every practitioner cites. Mottershead and Friswell (1993, JSV 167(2)) is the foundational survey. Friswell and Mottershead, Finite Element Model Updating in Structural Dynamics (Kluwer, 1995), remains the standard monograph covering model preparation, data acquisition, parameter selection, error localization, and estimation. Mottershead, Link, and Friswell (2011, MSSP 25(7), "The sensitivity method in finite element model updating: A tutorial") documents the method that has proven most successful on industrial-scale problems and underlies most commercial updating codes (e.g., FEMtools, Attune).

A consistent theme across this literature: updating is an ill-posed inverse problem. The number of parameters that can be reliably estimated is limited by the information content of the data, not by the number of candidate parameters. A model that reproduces test data through unphysical parameter changes is worse than an uncorrelated model, because it has lost predictive validity outside the measured configuration. Discrepancy has three distinct sources that demand different remedies: idealization error (wrong physics, e.g., missing joint flexibility, wrong boundary conditions), discretization error (mesh), and parameter error. Only the last is properly addressed by parameter updating; the first two must be fixed by remodeling before updating begins, and error localization techniques exist to help distinguish them.

## 2. Correlation metrics

### Modal domain

Frequency percent difference for paired modes is the primary scalar metric. Mode pairing and shape agreement use the Modal Assurance Criterion (MAC, Allemang and Brown 1982; comprehensive retrospective in Allemang 2003), which measures shape colinearity but is mass-blind and insensitive to scaling. Aerospace practice supplements or replaces MAC with mass-weighted orthogonality and cross-orthogonality checks, computed against a reduced (test-DOF) analytical mass matrix. NASA-STD-5002 (Rev B approved 2026) specifies the cross-orthogonality matrix as phi_T^T M_A phi_A with diagonal terms above 0.9 and off-diagonal terms typically below 0.1 for verification-critical models; typical frequency criteria are within roughly 3 to 5 percent for primary modes and 10 percent for secondary modes (see also Hasselman, Chan, and Zimmerman, "Criteria for Modeling Accuracy," IMAC 2000, which surveys NASA and USAF practice). Kammer's work on direct correlation of cross-orthogonality (NASA NTRS 19940033745) argues that correlating the cross-orthogonality matrix itself is more efficient and better aligned with the acceptance metric than correlating shape components. COMAC and enhanced COMAC localize shape disagreement to specific DOFs. Important caveats: MAC is biased optimistic with few sensors; cross-orthogonality pass rates are sensitive to the TAM reduction and number of modes retained (Monte Carlo studies on spacecraft models show pass probability is dominated by reduction choices); and good modal correlation does not guarantee good FRF prediction, since the two are demonstrably not always correlated.

### FRF domain

When the deliverable data are FRFs, use the FRF-domain analogs. FRAC (Frequency Response Assurance Criterion, Heylen and Lammens 1996; Nefske and Sung) is the MAC analog applied per FRF across frequency: it compares one measured and one predicted FRF over a band, yielding a 0-to-1 scalar per sensor/reference pair. FDAC (Frequency Domain Assurance Criterion, Pascual, Golinval, and Razeto 1997) is the transpose concept: it compares the full response vector across all DOFs at analysis frequency omega_a against test frequency omega_e, producing a MAC-like surface whose ridge reveals the frequency shift between model and test. The improved FDAC formulation uses the cosine (real inner product) rather than modulus so that it is phase-sensitive on [-1, 1], preventing spurious pairing of FRFs 180 degrees out of phase. The Frequency Response Scale Factor (FRSF) is the MSF analog and captures amplitude/damping-driven scale errors. Practical use, per Pascual et al. and subsequent applications: FDAC identifies the frequency shift and selects a well-conditioned set of updating frequencies; FRAC and FRSF quantify residual amplitude error. Marinone and Butland (ATA Engineering, IMAC) provide a practical comparison of FRF correlation techniques and note that FRF correlation is far less researched than mode shape correlation, so metric choice and thresholds are less standardized. Kammer and coworkers have extended frequency-domain orthogonality metrics to parallel modal acceptance criteria in high modal density regimes where modal extraction breaks down, which is the relevant regime above the first few dozen modes of built-up structures.

Practical guidance embedded in this literature: compare FRFs on log-magnitude scale; weight residuals to avoid antiresonance-dominated fits; expect FRAC to degrade quickly with small frequency shifts even when mode shapes are excellent, so never interpret raw FRAC without first accounting for the frequency shift FDAC reveals.

## 3. Test-analysis models, reduction, and expansion

Correlation requires a common DOF set. Two routes: reduce the model to the sensor set (TAM) or expand test shapes to the full model.

Reduction methods, in increasing fidelity for the target modes: static/Guyan reduction (Guyan 1965), robust and mode-independent but degrades where inertia at omitted DOFs matters; Improved Reduced System (IRS, O'Callahan 1989), adding a first-order inertia correction; dynamic reduction at a chosen frequency; Modal TAM and SEREP (System Equivalent Reduction Expansion Process, O'Callahan, Avitabile, and Riemer 1989), which reproduce the retained analytical modes exactly. The tradeoff, documented in the TAM comparison literature (e.g., Avitabile; Blelloch and Stabb; Chipman), is that SEREP/Modal TAM orthogonality results are exact for target modes but more sensitive to sensor set deficiencies and to modes outside the retained basis, while Guyan TAMs are more forgiving but smear mass. Hybrid TAMs attempt to combine both. The choice of TAM materially changes cross-orthogonality outcomes, so report which TAM was used with any orthogonality result.

Expansion methods mirror reduction: Guyan/static expansion, dynamic expansion, SEREP expansion, and minimum dynamic residual expansion (MDRE, Balmès). SEREP expansion projects test shapes onto the analytical mode basis, so basis selection matters: including too many analytical modes fits noise, too few truncates content. Expansion is required for full-field visualization, strain/load recovery from test shapes, and for updating formulations that need full-order residuals.

## 4. Pretest planning and sensor adequacy

Correlation quality is largely fixed at test planning. The dominant method is Effective Independence (EfI, Kammer 1991), which iteratively removes candidate DOFs to preserve the determinant (Fisher information) of the target mode partition, maximizing linear independence and signal strength of target modes. Variants include triaxial EfI (Kammer and Tinker 2004), sensor set expansion rather than reduction for large candidate sets (Kammer 2004), modal kinetic energy weighting (MKE), and comparisons against optimal experimental design (ASME Letters Dyn. Sys. Control, 2022). Adequacy checks before test: off-diagonal terms of the self-MAC of the analytical target modes at the sensor set (aim well below 0.1), TAM orthogonality of target modes, and driving point residues for exciter placement. When correlating to an existing test (the agent's typical situation), run these same checks on the delivered sensor set first; a rank-deficient sensor set explains poor MAC/orthogonality without any model error, and no updating should proceed until observability is established.

## 5. Deterministic updating methods

### Direct (one-step matrix) methods

Reference-basis and Lagrange-multiplier methods (Baruch and Bar-Itzhack 1978; Berman and Nagy 1983) adjust global M and K matrices in one step to reproduce measured modes exactly. They are fast and reproduce the test perfectly, but the corrections are spread unphysically across the matrices, destroy sparsity and connectivity, and yield no engineering insight or predictive extrapolation. The modern review literature (e.g., Sharma and Bagha's state-of-the-art review, AIMS Materials Science 2021) still covers them, and they see use for producing analytically consistent TAMs, but the consensus since the 1990s is that they are unsuitable as the primary correlation tool for design models.

### Iterative sensitivity (modal-based) methods

The workhorse. Per the Mottershead, Link, Friswell tutorial: form residuals from eigenvalue differences and (optionally) mode shape or MAC residuals; compute eigenvalue/eigenvector sensitivities with respect to physical parameters (Fox and Kapoor derivatives, Nelson's method for eigenvectors); solve the weighted, regularized least-squares problem iteratively. Key practice points from that tutorial and Friswell-Mottershead:

Parameter selection dominates outcome. Parameters should be uncertain, sensitive to the measured outputs, and physically justifiable (joint stiffnesses, boundary springs, effective moduli of jointed or bonded regions, nonstructural mass), not blanket element-level moduli. Substructure or region-level parameterization keeps the problem overdetermined. Sensitivity-based error localization and subset selection (Friswell, Garvey, Penny) help choose among candidates.

Weighting and regularization are mandatory. Weight residuals by inverse measurement variance; eigenvalue residuals are far more accurate than shape residuals and should be weighted accordingly. Tikhonov regularization with side constraints toward the initial parameter values, with the regularization parameter chosen by L-curve or cross-validation (Ahmadian, Mottershead, Friswell), controls ill-conditioning. Monitor parameter changes: corrections beyond several tens of percent from nominal signal idealization error, not parameter error.

Convergence practice: re-pair modes by MAC every iteration, since mode order commonly swaps during updating; check condition number of the weighted sensitivity matrix; validate against data not used in updating (held-out FRFs, alternate configurations).

### FRF-based (response) methods

Directly minimize FRF residuals, avoiding modal extraction entirely. Two classical formulations: input residual/equation error (Fritzen; Larsson and Sas), which is linear in parameters but biased by noise, and output residual (Lin and Ewins 1994; Imregun, Visser), which is unbiased but nonlinear and requires good starting models. Grafe's thesis and the Pascual line of work address the central pathology: FRF residuals at fixed frequency conflate amplitude error with frequency shift, so naive objective functions are violently nonconvex near resonances. Remedies established in the literature: use FDAC to pair frequencies and select updating frequencies away from resonances and antiresonances where sensitivity is smooth; use log-magnitude residuals; include a damping model (even proportional) before amplitude information is used, since undamped models make resonance-band residuals meaningless; consider correlation-based objective functions (maximize FRAC/shape correlation rather than minimize raw difference). Hybrid strategy common in practice and supported by comparative studies: converge frequencies and shapes with modal residuals first, then refine damping and amplitude with FRF residuals over selected bands.

FRF-based updating has specific advantages for the stated use case (new test data delivered as FRFs): no modal extraction errors or mode pairing ambiguity, usable in high modal density bands, data at every frequency line, and it naturally accommodates the drive-point and transfer measurements as delivered. Its costs are noise sensitivity, the damping requirement, and stronger dependence on the starting model.

### Optimization and metaheuristic variants

A large applied literature substitutes global optimizers (GA, PSO, whale, etc.) and response surface methods for gradient solutions (e.g., recent Scientific Reports and Archives of Computational Methods work combining Kriging surrogates with swarm optimizers). These help when sensitivities are unavailable or the objective is nonsmooth, but they do not resolve ill-posedness; identifiability and parameterization discipline matter just as much.

## 6. Stochastic and Bayesian updating

Deterministic updating calibrates one model to one dataset. When test data exhibit variability (reassembly, unit-to-unit, environmental) or when uncertainty on updated parameters must be quantified, the field splits into three streams, well compared on the DLR AIRMOD benchmark (a bolted aircraft-like replica of GARTEUR SM-AG19, disassembled/reassembled 130 times to build a modal variability database):

Covariance/perturbation sensitivity methods (Govers and Link 2010, MSSP): adjust parameter means and covariance matrix so predicted modal statistics match measured statistics. Efficient, assumes approximate normality.

Interval and non-probabilistic methods (Khodaparast, Mottershead; Kriging-predictor interval updating): bound parameters without distributional assumptions; more conservative, more robust with scarce data.

Bayesian methods (Beck and Katafygiotis 1998, the foundational probabilistic-logic framework; Yuen's monograph; TMCMC and related samplers by Ching and Chen, Papadimitriou): posterior distributions over parameters given priors and a likelihood built on modal or FRF residuals. The 2025 state-of-the-art review in Probabilistic Engineering Mechanics (Kiran, Das, Bansal) organizes likelihood formulations across time, frequency, and modal domains and covers model class selection, hierarchical frameworks, and SHM links. Hierarchical Bayesian formulations (Behmanesh and Moaveni; Sedehi, Papadimitriou, Katafygiotis; Song et al. 2020 overview) additionally model dataset-to-dataset variability and prevent the overconfidence that standard Bayesian updating exhibits with large datasets. Comparative findings (Patelli et al. 2017, Archive of Applied Mechanics; the AIRMOD Bayesian-vs-interval studies): Bayesian gives the richest description when data are plentiful and priors defensible; interval methods give more objective bounds with scarce data; sensitivity/covariance methods remain the most computationally economical. Bayesian model class selection (evidence-based, Ockham penalty; Mthembu et al. 2011) is the principled tool for choosing among competing parameterizations, directly relevant to deciding which candidate error sources to include.

Model discrepancy deserves explicit mention: Kennedy-O'Hagan style formulations and GP-based discrepancy terms (as in statFEM and related work) separate parameter error from structural model error, which protects against parameter bias when the model form is imperfect. Ignoring discrepancy is the main mechanism by which Bayesian updating produces confident but wrong parameters.

## 7. Surrogates and machine learning

Because sampling-based UQ requires thousands of model evaluations, surrogate-assisted updating is now standard: Kriging/GP emulators, polynomial chaos expansions, and neural network surrogates mapping parameters to modal or FRF features, with the FE model retained as ground truth (miter gate FE-vs-surrogate comparison, Engineering Structures 2022; VAE plus PCE frameworks, 2024; multi-fidelity ROM plus ANN surrogates, Torzoni et al., MSSP 2023). The Bayesian Learning in Structural Dynamics review (arXiv 2505.22223) categorizes mainstream, hierarchical, sparse, and approximate Bayesian variants and their ML integrations. Practice notes: validate the surrogate on held-out FE runs before inference; keep surrogate training bounds wider than the expected posterior; refit adaptively if the posterior migrates toward the boundary.

## 8. Damping, joints, and boundary conditions

FRF amplitude correlation is impossible without a damping model; the updating literature generally identifies modal or proportional damping from test (half-power or circle fit per mode, or as updating parameters in FRF methods) rather than predicting it. Joints and boundary conditions are the most common physical source of frequency error in built-up structures; the standard remedy is parameterizing them explicitly (springs, thin-layer elements per Ahmadian and Mottershead, RFMB substructure formulations for bolted interfaces) rather than smearing corrections into panel stiffness. FEMU has also been shown effective at identifying boundary condition variation itself (ISMA 2020, Contribution 226). For test configurations, free-free suspension with measured rigid body frequencies well below the first elastic mode remains best practice because it removes boundary uncertainty from the correlation problem entirely.

## 9. Standards, acceptance criteria, and benchmarks

NASA-STD-5002B (loads analysis model verification) codifies the aerospace criteria above and mandates model verification checks (rigid body checks, free-free strain energy, mass properties) before correlation. NASA-HDBK-7005 (dynamic environmental criteria) and the CM-2 lessons-learned report (NASA TM-2002-211692, plus or minus 5 percent fundamental, plus or minus 10 percent higher modes) illustrate program-level practice. ECSS-E-ST-32-11 (modal survey assessment) is the European counterpart. Benchmarks for method validation: GARTEUR SM-AG19, DLR AIRMOD, and the various IMAC round-robin structures; these are the datasets on which the stochastic method comparisons in Section 6 were run.

## 10. Synthesis: recommended workflow for an agent

1. Verify the model before touching parameters: units, mass properties, rigid body modes, constraint and mesh quality checks, per NASA-STD-5002 practice.
2. Assess the test data: coherence, reciprocity of transfer FRFs, drive point phase behavior, and modal extraction quality if modal parameters are supplied. Establish sensor set observability of target modes (self-MAC, EfI-style checks) before attributing error to the model.
3. Build the common DOF space: choose and document a TAM (Guyan for robustness, SEREP/Modal for target-mode fidelity), or expand test shapes; recognize that the choice changes orthogonality outcomes.
4. Correlate before updating: frequency differences, MAC/cross-orthogonality for modes; FDAC to find frequency shift structure, then FRAC and FRSF for FRF data. Diagnose whether discrepancy pattern indicates global stiffness/mass error (uniform frequency scaling), local error (isolated modes, COMAC hotspots), or idealization error (shape topology mismatch, missing modes).
5. Fix idealization errors by remodeling; only then parameterize the residual uncertainty in a small, physically justified set (joints, boundaries, effective properties, nonstructural mass), guided by sensitivity analysis and error localization.
6. Update with modal residuals first (weighted, regularized sensitivity method), re-pairing modes each iteration; refine with FRF residuals over FDAC-selected bands once a damping model is in place. Cap and scrutinize parameter excursions.
7. Quantify uncertainty when the application requires it: covariance or Bayesian updating with an explicit discrepancy term, surrogate-accelerated if sampling; use evidence/model class selection to arbitrate between parameterizations.
8. Validate on held-out data (unused FRFs, alternate boundary or mass configurations) and report against the applicable acceptance criteria (frequency percent, cross-orthogonality/MAC thresholds, FRAC by band), with the TAM and weighting choices documented.

## 11. Key references

Mottershead JE, Friswell MI (1993). Model updating in structural dynamics: a survey. JSV 167(2):347-375.
Friswell MI, Mottershead JE (1995). Finite Element Model Updating in Structural Dynamics. Kluwer.
Mottershead JE, Link M, Friswell MI (2011). The sensitivity method in finite element model updating: a tutorial. MSSP 25(7):2275-2296.
Allemang RJ (2003). The modal assurance criterion: twenty years of use and abuse. Sound and Vibration.
Pascual R, Golinval JC, Razeto M (1997). A frequency domain correlation technique for model correlation and updating. IMAC XV.
Heylen W, Lammens S (1996). FRAC: a consistent way of comparing frequency response functions. Identification in Engineering Systems.
Lin RM, Ewins DJ (1994). Analytical model improvement using frequency response functions. MSSP 8(4).
Guyan RJ (1965). Reduction of stiffness and mass matrices. AIAA J 3(2):380.
O'Callahan J, Avitabile P, Riemer R (1989). System equivalent reduction expansion process (SEREP). IMAC VII.
Kammer DC (1991). Sensor placement for on-orbit modal identification and correlation of large space structures. J. Guidance 14(2).
Baruch M (1978); Berman A, Nagy EJ (1983). Direct matrix updating methods. AIAA J.
Beck JL, Katafygiotis LS (1998). Updating models and their uncertainties I: Bayesian statistical framework. J. Eng. Mech. 124(4):455-461.
Govers Y, Link M (2010). Stochastic model updating: covariance matrix adjustment from uncertain experimental modal data. MSSP 24(3):696-706.
Govers Y, Khodaparast HH, Link M, Mottershead JE (2015). A comparison of two stochastic model updating methods using the DLR AIRMOD test structure. MSSP 52-53.
Patelli E, Govers Y, Broggi M, Gomes HM, Link M, Mottershead JE (2017). Sensitivity or Bayesian model updating: a comparison of techniques using the DLR AIRMOD test data. Arch. Appl. Mech. 87.
Song M, Behmanesh I, Moaveni B, Papadimitriou C (2020). Accounting for modeling errors and inherent structural variability through a hierarchical Bayesian model updating approach: an overview. Sensors 20(14).
Kiran K, Das S, Bansal S (2025). A state-of-the-art review of Bayesian finite element model updating techniques for structural systems. Probabilistic Engineering Mechanics.
Hasselman TK, Chan C, Zimmerman DC (2000). Criteria for modeling accuracy: a state-of-the-practice survey. IMAC XVIII.
NASA-STD-5002B. Load Analyses of Spacecraft and Payloads (model verification and correlation criteria).
Marinone T, Butland A. Comparison of FRF correlation techniques. IMAC (ATA Engineering; OSTI 1314611).
