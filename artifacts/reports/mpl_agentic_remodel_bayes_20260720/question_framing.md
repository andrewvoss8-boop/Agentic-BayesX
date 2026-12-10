# Question framing

## Engineering decision

Decide whether the existing MPL test records justify spending the campaign budget on Bayesian updating and
agent-versus-random genuine remodeling, or whether a better synchronized modal test is required first.

## Questions and objective

- Campaign research question (not evaluated after the Stage-0 stop): does diagnosis-guided genuine
  remodeling plus Bayesian property updating beat B0, B1, B2, and equal-budget random on locked held-out MPL
  conditions?
- Stage-0 question (evaluated): can the strongest legally supported existing-data observable distinguish B0,
  B2, and four deliberately different model-form perturbations beyond empirical/input uncertainty and a
  chance matcher?
- Objective: maximize balanced six-class recovery while requiring decision-relevant separation. The metric is
  unitless classification fraction plus two audit ratios: B0-B2 signal divided by the 95th-percentile
  observable uncertainty, and fraction of all 15 menu pairs at or above 2x uncertainty.

## Frozen success criteria

- Recovery >=0.70 and Wilson 95% lower bound above the chance matcher 95th percentile.
- B0-B2 signal/uncertainty >=2.0.
- At least 0.80 of pairwise menu contrasts at or above 2x uncertainty.
- At least three physical response families, finite statistics, legal acquisition, and conservative nuisance
  arm (6 dB forcing color for acoustic data; empirical tap resampling for response-only features).

The full campaign's S1-S4 thresholds remain as stated in `RUNNER_PROMPT.md`, but are NOT EVALUATED because no
observable cleared Stage 0. No scalar primary held-out score, split, prior, science checker, model search, or
posterior was frozen.

## Choice authority

- Stage 0 may choose only among the four observable capability classes and the frozen validity menu.
- No agent/search choice was opened; DEV query budget used = 0, eigensolves = 6 Stage-0 validity solves,
  optimizer starts = 0, posterior runs = 0.
- Human judgment remains: authorize the requested instrumented test, choose exact hardware-accessible sensor
  points, and decide whether the campaign should be re-dispatched after new data.

## What would make this the wrong question

If the engineering need is only to reproduce the already-observed ruler coupling shift, the full remodeling
comparison is unnecessarily broad. If the need is a deployable digital twin or unregistered condition
extrapolation, the existing single-build/single-axis data are insufficient regardless of Stage-0 metric.
