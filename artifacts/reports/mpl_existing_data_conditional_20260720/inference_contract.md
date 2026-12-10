# Inference contract — MPL existing-data-only conditional ensemble

## Why NUTS/HMC is NOT the primary sampler here
The observable is an exact peak extraction plus bidirectional set matching — non-differentiable. The default
project sampler is NUTS/HMC (No-U-Turn Sampler / Hamiltonian Monte Carlo), which needs a differentiable forward
model and likelihood. We do NOT smooth or replace the observable merely to claim NUTS. Therefore the primary
sampler is a gradient-free population method on the explicit generalized-Bayes update. NUTS is deliberately not
used and MUST NOT be labeled "NUTS active" anywhere.

## Generalized-Bayes update (exact feature loss)
p_tau(theta | D_train, M) ∝ p(theta | M) * exp[ -L_train(theta, M)^2 / (2 * tau_fold^2) ]

- theta = six log stiffness multipliers; prior log(theta_g) ~ Normal(0, 0.12) primary (0.06 / 0.24 sensitivity).
- L_train = equal-family transfer-feature loss [%] (quantity contract Q4).
- tau_fold = max(0.7171801071%, fold_q95) (Q5); sensitivity 1x / 2x / 4x.
- This is a loss-tempered generalized posterior, not a physical measurement likelihood. Every weight/interval is
  labeled accordingly. No result is a "true posterior model probability".

## Sampler
- Preferred: **Transitional MCMC (TMCMC)** — a population/tempered sampler that walks a set of "particles"
  (candidate parameter vectors) from the prior to the generalized posterior through a schedule of intermediate
  tempered distributions. Record: tempering schedule (beta ladder), particle count, resampling effective sample
  size (approx. number of equally weighted particles), proposal acceptance, seeds, and evidence-integral
  uncertainty.
- Acceptable fallback: sequential importance / resample-move sampling if TMCMC is unavailable, with the same
  diagnostics and an explicit stated reason. Neither is ever called NUTS/HMC.
- Deterministic multi-start optimization may SCREEN proposals but cannot produce intervals or model weights.
- **Known-answer validation required before any real score:** recover a synthetic-truth theta from synthetic
  features to within tolerance; only then run real folds.
- At least **three independent population seeds** per updatable class/fold; require stable marginal quantiles and
  model ordering. If diagnostics fail, report the update as "not numerically established" and retain the prior
  ensemble (do not report a clean pass).

## Exact-versus-reduced calculations
- Reduced/modal sensitivities may screen proposals and accelerate sampling ONLY after exact nominal agreement is
  shown. Every class receives an exact full-order solve at its generalized-posterior median/MAP point per fold.
- Validate >= 8 stratified generalized-posterior draws per reported finalist against candidate-own exact solves.
- Inflate predictive uncertainty by the measured reduced-to-exact gap; if the gap changes the ordering, withdraw
  the ordering.

## Identifiability (Modal / Eigenproblem Identifiability Gate)
- Modal strain-energy fraction f_{i,g} = (phi_i^T K_g phi_i) / lambda_i, normalized over parameter groups, for
  every calibration mode and stiffness group; report which modes/paths carry each group's signal.
- Sensitivity FIM J^T Sigma^-1 J at the realized feature/discrepancy floor per fold; eigenvalues/eigenvectors;
  how many parameter combinations clear prior precision; which raw parameters mix in strong/weak combinations.
- A sampler broad/multimodal in raw parameters but stable in transfer features = under-identification finding,
  not a sampler bug. For any low-sensitivity claim, run a finite perturbation and classify: in-load-path but
  below floor / out of load path / confounded.

## Numerics / compute
- Long jobs run detached, checkpoint by fold/model/seed, pin BLAS threads to one, float64, resume without
  restarting completed units. Hash-address every fold/model/seed result. A code/config/model change invalidates
  dependent checkpoints.

## Budgets (hard)
- 6 physical classes max (5 used) + 3 negative controls; 5 outer folds; 3 population seeds per updatable
  class/fold; <= 120 full-order eigensolves incl. exact confirmations and resolution sensitivity; no adaptive
  DEV queries; no vault queries; 6 optimizer starts only for labeled screens; stop new computation if disk < 2 GiB.
