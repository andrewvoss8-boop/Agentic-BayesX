# Findings — MPL existing-data-only conditional ensemble (YELLOW — existing-data-only, no external validation)

Data facts: 13 response-only records, one build, 10 kHz, one acceleration channel each, shield-normal/global-X,
no force channel, no simultaneous output pair or shared clock; tap hits and Welch frames are within-run
repeats; one acoustic run per location; no untouched vault. Ruler records registered but unused (no V-gated
forward model). All weights below are loss-tempered plausibility weights, never truth probabilities.

1. **Plausibility set = {B2} by the pre-registered 2-paired-SE rule; NOT a conditional preference.** The
   permitted sentence is: "The existing records support this plausibility set; they do not resolve a unique
   model beyond empirical and forcing uncertainty." B2 fails 5 of the 6 conditional-preference conditions
   (folds 2/5, coverage 0.04–0.36 vs 0.90, acoustic reversal in 2 families, floor-doubling collapse, sampler
   not numerically established).
2. **Model discrepancy dominates property uncertainty.** Held-out feature losses 4.5–10% vs the 0.72% repeat
   floor; inter-model gaps ≲0.4%. This is a model-form problem the six stiffness multipliers cannot fix.
3. **The common property update adds no conditional value.** B1 beats B0 in 2/5 folds; B0 beats B1 by 2SE in
   3/5 — mild training-family overfit. B2 is not distinguishable from B1 (2/5 folds).
4. **Validity controls did their job.** Half-shield-thickness N1 posts the best raw mean loss (6.41%) of all
   nine candidates: the score can be moved further by a non-physical change than by any admitted physical
   class, so low loss must never be read as physical truth here. (N1/N2/N3 are excluded from finalists by
   construction.)
5. **Identifiability:** 3/6 parameter combinations clear prior precision at the realized floor (all folds);
   shield-bend dominates (mean strain-energy fraction 0.71); K_shield_mem and K_plate_bend are in the load
   path but below the floor (unidentifiable here due to discrepancy, not absence); raw-parameter posteriors are
   broad/multimodal while feature-space predictions agree — an under-identification finding.
6. **Sampler honesty:** TMCMC known-answer PASSED (after two preserved failed attempts and a mixing fix), but
   the full sweep is reported **not numerically established** under the pre-registered 3-seed rules; the prior
   ensemble is retained as the reference and no interval here is called converged.
7. **Acoustic 6 dB arm does not rescue or confirm the tap ordering** (rank agreement poor), consistent with the
   predecessor's 0.270× acoustic separation.
8. **Data-removal narrowing** worst ratio 0.52 (B2/valve fold), reproduced 3/3 seeds, explained by loss
   geometry (removal of the flat forcing-confounded valve path steepens the remaining surface).
9. **Ensemble feature gaps are localized and physical-looking:** the model-averaged ensemble misses ~10 of 11
   observed valve-path features and clusters of low-frequency shield/top-left features — concrete targets for
   any future model-form work, and the reason the valve fold is easiest for every model (few matchable
   features).
10. **Budgets/integrity:** 50/120 eigensolves, zero adaptive/vault queries, frozen menu untouched, checker
    SHA-locked pre-science and unmodified; overall status is capped at YELLOW by construction.
