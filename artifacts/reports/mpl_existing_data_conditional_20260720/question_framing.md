# Question framing — Question and Decision Gate

## Decision supported
Choose a conservative model ensemble for interpretation **within the measured MPL conditions**, and identify
which structural-property combinations may be adjusted without pretending the data validate one model class.

## Primary question
Using only the 13 frozen response-only records, which of B0, B1, B2, and a small source-supported model-form
menu remain predictively plausible under complete response-family holdouts and empirical uncertainty?

## Secondary questions
- Does property updating improve B0 on held-out response families beyond paired bootstrap uncertainty?
- Does the D43 human control remain distinguishable after the same property update and discrepancy floor?
- Do any physically supported genuine model-form classes improve held-out feature prediction robustly?
- Which raw parameter combinations clear the realized discrepancy floor, and which remain confounded?
- Does acoustic evidence under 6 dB forcing-color uncertainty agree with the tap-feature ordering?

## Objective / success metric
Primary held-out loss = equal-response-family mean symmetric transfer-feature distance [%] (lower better).
Dense paths get no extra weight. Discrepancy floor `tau_fold = max(0.7171801071%, fold_q95)`. Model plausibility
= loss-tempered generalized-Bayes weight (NOT a posterior probability of truth).

## What optimization/search is allowed to choose
Nothing adaptive. The menu is frozen before the first score. There is NO agent-versus-random search, NO adaptive
DEV query loop, NO vault. The generalized-Bayes sampler explores continuous property multipliers inside each
frozen class only; it never selects or edits the menu.

## What remains human judgment
- Whether a conditionally preferred ensemble is useful for downstream engineering work.
- Whether effective parameter shifts are accepted as calibration devices rather than physical corrections.
- Whether an inconclusive ensemble is operationally adequate.

## What would make this the wrong question
The framing is wrong for absolute acceleration, force, apparent mass, calibrated accelerance, phase, coherence,
unmeasured hardware states, new axes, new builds, or universal extrapolation. None is supported by the data.
This card does not test agent intelligence; adaptive search is deliberately excluded because the predecessor
already showed the B0/B2 decision pair sits below the registered discrimination threshold (1.521x vs 2.0x).
