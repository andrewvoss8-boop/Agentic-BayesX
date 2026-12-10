# Priority deliverables

Dispatch accepted from the 2026-07-20 autonomous campaign card. Stage 0 is a priority deliverable, not
preliminary exploration: if no legally admissible observable discriminates the frozen model menu beyond
measurement and matching uncertainty, the required completed outcome is a checked YELLOW stop plus a
specific minimum-test request. The later deliverables apply only if Stage 0 is GREEN.

| Priority | Interpretation | Acceptance criterion | Delivery artifact |
|---|---|---|---|
| P0 Observable validity | Audit all 13 records; classify their strongest legal observable; test B0, B2, and at least four frozen genuine perturbations against a chance/null matcher | Locked precheck is RED on empty; independently recomputed `out/validity_gate.json`; GREEN to continue or documented YELLOW stop | `data_admissibility_contract.md`, `condition_registry.json`, `precheck_config.json`, `precheck.py`, `PRECHECK.sha256`, `out/validity_gate.json` |
| P1 One-dispatch campaign | Staged, resumable execution from data audit through checked packet, respecting every stop rule | `RUN_STATE.json` and hash-addressed checkpoints recover from restart; `bash run_all.sh` verifies or reconstructs non-raw artifacts | `RUN_STATE.json`, checkpoints, `run_all.sh`, `manifest.json`, `runtime.json` |
| P2 Fair comparison | Freeze B0 untouched prior, B1 property-only Bayes, B2 human D43 plus Bayes, equal-budget random R, and diagnosis-guided A | Same priors, update machinery, operator family quotas, DEV queries, optimizer starts, eigensolves, and posterior budgets for comparable arms | Frozen registries/config plus query/runtime logs |
| P3 Genuine remodeling | Connectivity, geometry, formulation, mesh, and missing-hardware classes are executable or symmetrically V-gate-blocked | Versioned candidate specs and passing pre-score V-gates; property scalings never counted as remodeling | `out/candidates/`, `out/vgates/`, `out/operator_registry.json` |
| P4 Bayesian updating | Continuous properties are updated inside each surviving model class using the admissible likelihood | Default NUTS/HMC (No-U-Turn Sampler / Hamiltonian Monte Carlo), at least four chains, all-variable max R-hat <= 1.05, min effective sample size >= 200 for reported parameters, divergence fraction < 2%; otherwise explicit YELLOW fallback labeling | Per-arm posterior artifacts and diagnostics |
| P5 Locked held-out trust map | Compare B0/B1/B2/R/A on complete held-out physical regimes and return condition-scoped QOI trust, never universal correlation | Exact candidate-own scores; coverage/sharpness/accuracy components; S1-S4 and class-level verdicts propagated to overall checker status | `packet.md`, `findings.md`, `out/verdicts.json`, `checker_report.json` |
| P6 Auditability | Expose assumptions, quantity conventions, data counts, identifiability, sensitivity, resolution, references, figures, and limitations | Artifact-backed checks, figure provenance/invalidity stamps, Tufte lint and legibility QA, immutable checker hashes | Ledgers/contracts, scripted figures, QA artifacts, `CHECKER.sha256`, `REUSED_code.sha256` |
