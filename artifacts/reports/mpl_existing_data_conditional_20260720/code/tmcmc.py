#!/usr/bin/env python3
"""UPDATE stage: Transitional MCMC (TMCMC) generalized-Bayes update on the exact feature loss.

The observable (exact peak extraction + bidirectional set matching) is non-differentiable, so NUTS/HMC is NOT
used and is not claimed; this is the loss-tempered generalized posterior of the inference contract:
    p_tau(theta | D_train, M) ∝ p(theta|M) * exp[-L_train(theta,M)^2 / (2 tau_fold^2)]
run with the D3-frozen TMCMC settings (150 particles, adaptive CoV~1 tempering, systematic resampling, one
Gaussian RW-MH move stage per level, proposal cov = 0.2^2 x weighted particle cov, seeds {101,102,103}).

Sampling runs in the class-own frozen reduced basis (card 6.4); exact full-order confirmations happen in the
EXACT stage. Resumable: one checkpoint per (class, fold, seed) under checkpoints/tmcmc/. Known-answer
validation (D3) must pass before any real-fold run; it uses ONLY synthetic features, no observed data.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402

WS = fem.WS
CK = WS / "checkpoints" / "tmcmc"
CK.mkdir(parents=True, exist_ok=True)
OUTS = WS / "out" / "sampler"
OUTS.mkdir(parents=True, exist_ok=True)

N_PART = 150
PRIOR_SD = 0.12
SEEDS = [101, 102, 103]
UPDATABLE = ["B1", "B2", "M1_feet_boundary", "M2_shield_connectivity",
             "N1_shield_t_half", "N2_missing_white_box", "N3_missing_valve_assembly"]
STRUCTURE_OF = {c: ("B0" if c == "B1" else c) for c in UPDATABLE}
FOLDS = {f"fold_hold_{f}": [x for x in fem.FAMILIES if x != f] for f in fem.FAMILIES}
FOLDS["all_families"] = list(fem.FAMILIES)

FLOORS = json.loads((WS / "out" / "features" / "discrepancy_floor.json").read_text())
OBS = {k: np.array(v, dtype=float) for k, v in
       json.loads((WS / "out" / "features" / "observed_features.json").read_text())["observed_features_hz"].items()}
INHERITED = FLOORS["inherited_global_floor_percent"]


def tau_for(fold: str) -> float:
    if fold == "all_families":
        return max(INHERITED, FLOORS["fresh_global_q95_percent"])
    return float(FLOORS["tau_fold_percent"][fold])


_red_cache: dict[str, dict] = {}


def load_reduced(structure: str) -> dict:
    if structure not in _red_cache:
        d = np.load(WS / "checkpoints" / f"reduced_{structure}.npz")
        _red_cache[structure] = {
            "freqs0": d["freqs0"], "K_fixed": d["K_fixed"], "loc": d["loc"], "acoustic": d["acoustic"],
            "K_common": {g: d[f"Kc__{g}"] for g in fem.COMMON},
        }
    return _red_cache[structure]


def make_loss(structure: str, families: list[str], observed: dict[str, np.ndarray]):
    red = load_reduced(structure)
    paths = [p for p, (_r, _e, fam) in fem.TAP_PATHS.items() if fam in families]

    def loss(theta: np.ndarray) -> float:
        md = fem.reduced_solve(red, theta)
        pred = {}
        for p in paths:
            resp, exc, _f = fem.TAP_PATHS[p]
            pred[p] = fem.extract_peaks(fem.FGRID, fem.modal_curve(md, resp, exc, fem.FGRID))
        return fem.family_loss({p: observed[p] for p in paths}, pred, families)

    return loss


def tmcmc(loss_fn, tau: float, seed: int, n_part: int = N_PART, prior_sd: float = PRIOR_SD) -> dict:
    rng = np.random.default_rng(seed)
    theta = rng.normal(0.0, prior_sd, size=(n_part, 6))
    L = np.array([loss_fn(t) for t in theta])
    neg = L ** 2 / (2.0 * tau ** 2)   # phi(theta): tempered by beta
    beta = 0.0
    logZ = 0.0
    ladder, ess_hist, acc_hist, n_evals = [0.0], [], [], n_part

    while beta < 1.0:
        def cov_of(db: float) -> float:
            w = np.exp(-db * (neg - neg.min()))
            return float(np.std(w) / max(np.mean(w), 1e-300))
        lo, hi = 0.0, 1.0 - beta
        if cov_of(hi) <= 1.0:
            db = hi
        else:
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if cov_of(mid) > 1.0:
                    hi = mid
                else:
                    lo = mid
            db = max(lo, 1e-6)
        w_un = np.exp(-db * (neg - neg.min()))
        logZ += np.log(np.mean(w_un)) - db * neg.min()
        w = w_un / w_un.sum()
        ess = 1.0 / np.sum(w ** 2)
        beta += db
        ladder.append(round(beta, 6))
        ess_hist.append(round(float(ess), 1))
        # weighted covariance for proposal
        mu = w @ theta
        dev = theta - mu
        C = (dev * w[:, None]).T @ dev
        C = 0.2 ** 2 * (C + 1e-10 * np.eye(6))
        cho = np.linalg.cholesky(C)
        # systematic resampling
        pos = (rng.random() + np.arange(n_part)) / n_part
        idx = np.searchsorted(np.cumsum(w), pos)
        theta, L, neg = theta[idx].copy(), L[idx].copy(), neg[idx].copy()
        # D6: FIVE RW-MH move steps at current beta (rejuvenation against particle impoverishment)
        step_acc = []
        for _mv in range(5):
            prop = theta + rng.standard_normal((n_part, 6)) @ cho.T
            Lp = np.array([loss_fn(t) for t in prop])
            n_evals += n_part
            negp = Lp ** 2 / (2.0 * tau ** 2)
            log_a = (-beta * negp - 0.5 * np.sum(prop ** 2, 1) / prior_sd ** 2) \
                  - (-beta * neg - 0.5 * np.sum(theta ** 2, 1) / prior_sd ** 2)
            accept = np.log(rng.random(n_part)) < log_a
            theta[accept], L[accept], neg[accept] = prop[accept], Lp[accept], negp[accept]
            step_acc.append(float(np.mean(accept)))
        acc_hist.append(round(float(np.mean(step_acc)), 4))
        if len(ladder) > 60:
            break
    return {"theta": theta, "loss": L, "logZ": float(logZ), "beta_ladder": ladder,
            "resampling_ess": ess_hist, "acceptance": acc_hist, "n_evals": n_evals,
            "n_levels": len(ladder) - 1}


def known_answer() -> dict:
    """D3 known-answer test on the B1 reduced model with synthetic truth; no observed data used."""
    truth = np.array([0.15, -0.10, 0.08, -0.05, 0.12, -0.15])
    red = load_reduced("B0")
    md = fem.reduced_solve(red, truth)
    synth = {}
    for p, (resp, exc, _f) in fem.TAP_PATHS.items():
        synth[p] = fem.extract_peaks(fem.FGRID, fem.modal_curve(md, resp, exc, fem.FGRID))
    loss_fn = make_loss("B0", fem.FAMILIES, synth)
    tau = INHERITED
    res = tmcmc(loss_fn, tau, seed=SEEDS[0])
    med = np.median(res["theta"], axis=0)
    lo, hi = np.percentile(res["theta"], [2.5, 97.5], axis=0)
    prior_med_loss = loss_fn(np.zeros(6))
    post_med_loss = loss_fn(med)
    inside = [bool(lo[i] <= truth[i] <= hi[i]) for i in range(6)]
    crit1 = post_med_loss < prior_med_loss
    crit2 = post_med_loss <= tau  # D5: the tau-floored generalized posterior tolerates misfit ~tau by design
    # D5: informed-direction coverage (posterior covariance eigen-directions with SD < 0.5 x prior SD)
    mean = res["theta"].mean(axis=0)
    Cp = np.cov(res["theta"].T)
    evals, evecs = np.linalg.eigh(Cp)
    sds = np.sqrt(np.maximum(evals, 0.0))
    informed = sds < 0.5 * PRIOR_SD
    z = np.abs(evecs.T @ (truth - mean)) / np.maximum(sds, 1e-12)
    informed_ok = [bool(z[i] <= 1.96) for i in range(6) if informed[i]]
    crit3 = all(informed_ok) if informed_ok else False
    out = {
        "passed": bool(crit1 and crit2 and crit3),
        "truth_log_multipliers": truth.tolist(),
        "posterior_median": [round(float(x), 4) for x in med],
        "interval_95": [[round(float(lo[i]), 4), round(float(hi[i]), 4)] for i in range(6)],
        "truth_inside_95_raw_params": inside,
        "informed_directions": {"n_informed": int(np.sum(informed)),
                                "direction_sds": [round(float(s), 4) for s in sds],
                                "z_along_directions": [round(float(v), 3) for v in z],
                                "informed_mask": [bool(b) for b in informed]},
        "under_identified_directions_note": "directions with posterior SD >= 0.5 x prior SD are prior-dominated "
                                            "(see strain_energy.json: K_plate_bend/K_shield_mem near-zero in band); "
                                            "reported as under-identification, not sampler failure (D5)",
        "prior_median_loss_percent": round(float(prior_med_loss), 5),
        "posterior_median_loss_percent": round(float(post_med_loss), 5),
        "criteria": {"loss_improves": bool(crit1), "median_loss_within_tau": bool(crit2),
                     "truth_within_1p96sd_informed_directions": bool(crit3)},
        "tau_percent": tau, "n_levels": res["n_levels"], "acceptance": res["acceptance"],
        "beta_ladder": res["beta_ladder"],
        "sampler": "TMCMC (gradient-free population); not NUTS/HMC by design (non-differentiable exact feature loss)",
    }
    (OUTS / "known_answer_validation.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def run_all() -> None:
    ka_path = OUTS / "known_answer_validation.json"
    if not ka_path.is_file():
        print("[tmcmc] known-answer validation ...", flush=True)
        ka = known_answer()
        print(f"[tmcmc] known-answer passed={ka['passed']}", flush=True)
        if not ka["passed"]:
            print("[tmcmc] STOP: known-answer failed; no real-fold runs.", flush=True)
            return
    else:
        ka = json.loads(ka_path.read_text())
        if not ka["passed"]:
            print("[tmcmc] STOP: recorded known-answer failure.", flush=True)
            return

    jobs = [(c, f, s) for c in UPDATABLE for f in FOLDS for s in SEEDS]
    for i, (cid, fold, seed) in enumerate(jobs):
        ck = CK / f"{cid}__{fold}__s{seed}.npz"
        if ck.is_file():
            continue
        t0 = time.time()
        loss_fn = make_loss(STRUCTURE_OF[cid], FOLDS[fold], OBS)
        res = tmcmc(loss_fn, tau_for(fold), seed=seed)
        np.savez_compressed(ck, theta=res["theta"], loss=res["loss"], logZ=res["logZ"],
                            beta_ladder=np.array(res["beta_ladder"]),
                            resampling_ess=np.array(res["resampling_ess"]),
                            acceptance=np.array(res["acceptance"]),
                            n_evals=res["n_evals"], tau=tau_for(fold), seed=seed)
        print(f"[tmcmc] {i+1}/{len(jobs)} {cid} {fold} s{seed}: levels={res['n_levels']} "
              f"acc={res['acceptance']} logZ={res['logZ']:.3f} ({time.time()-t0:.0f}s)", flush=True)
    print("[tmcmc] all runs complete", flush=True)


if __name__ == "__main__":
    run_all()
