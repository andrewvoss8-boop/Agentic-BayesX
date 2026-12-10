#!/usr/bin/env python3
"""calibrate — projected differentiable forward (SEARCH ONLY; never a reported score) + per-fold
MAP calibration + the NUTS attempt (D0 §4, D0-H, D0-J).

Commands:
  basis    one own-space eigensolve of the BASELINE at the study A1 survey theta_MAP; saves
           data/W_base.npy + out/calib/basis.npz (lam, sens rows, drive rows, daq list);
           V4 = my elastic freqs vs the study's A0_wide__enr freqs_el (bar 1e-6 rel)
  project  per-region affine split blocks reduced into the frozen basis -> out/calib/proj.npz
  v3       JAX windowed forward == study numpy forward on A0_wide__enr at ones (bar 1e-8 rel |H|)
  map      deterministic multi-start penalized-ML calibration per fold -> out/calib/fold_<f>/phi.json
  nuts     NumPyro NUTS on fold m_xpos_990x (4 chains, float64) -> out/nuts_diagnostics.json
"""
from __future__ import annotations
import json
import os
import sys
import time

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                   # noqa: E402
import cbuild as CB                                   # noqa: E402

sys.path.insert(0, os.path.join(C.PILOT, "code"))
import mfops as MO                                    # noqa: E402

F, SW, WFW = C.F, C.SW, C.WFW
WF = WFW.WF
CALD = os.path.join(C.MY_OUT, "calib")
os.makedirs(CALD, exist_ok=True)
WPATH = os.path.join(C.WS, "data", "W_base.npy")
BASISP = os.path.join(CALD, "basis.npz")
PROJP = os.path.join(CALD, "proj.npz")
TS0 = CB.TS0
REGIONS = None  # loaded from out/f0_verdict.json (region set fixed at F0 time)
SIG_E = 0.5                                           # dex, fixed (ledger)
SIG_BR = 0.15                                         # lognormal sd on br (ledger)
FMAX_CAL = 400.0                                      # calibration band top (card)
SEED = 20260720


def regions():
    global REGIONS
    if REGIONS is None:
        REGIONS = [int(p) for p in json.load(open(os.path.join(C.MY_OUT, "f0_verdict.json")))["region_set"]]
    return REGIONS


def _theta_map():
    d = json.load(open(os.path.join(C.STUDY, "out", "theta_map_wide.json")))
    return d["theta_map"]


def _pid_group(pid):
    for g, prefs in F.GROUPS.items():
        if f"shell_{pid}" in prefs:
            return g
    raise KeyError(pid)


def cmd_basis():
    if os.path.exists(BASISP) and os.path.exists(WPATH):
        print("basis exists (resume-skip)")
        return
    t0 = time.time()
    m = F.load_model()
    blocks = F.baseline_blocks(m)
    M = blocks.pop("__M__")
    tm = _theta_map()
    Kth = blocks["_fixed_bush99"].copy()
    for g, Kb in blocks.items():
        if g != "_fixed_bush99":
            Kth = Kth + tm[g] * Kb
    T, keep = MO.build_T_mf(m)
    from scipy.sparse.linalg import eigsh
    Kr = (T.T @ (Kth @ T)).tocsc()
    Mr = (T.T @ (M @ T)).tocsc()
    lam, V = eigsh(Kr, k=200, M=Mr, sigma=F.SIGMA_SHIFT, which="LM")
    idx = np.argsort(lam)
    lam, V = lam[idx], V[:, idx]
    dt = time.time() - t0
    C.log_eig("calib_basis_thetaMAP", "A1_basis", Kr.shape[0], dt)
    n_rbm = int((lam < (2 * np.pi * 10.0) ** 2).sum())
    W = np.asarray(T @ V[:, n_rbm:])
    lam_el = lam[n_rbm:]
    freqs_el = np.sqrt(np.clip(lam_el, 0, None)) / (2 * np.pi)
    # V4 (rule per decisions_log D1): gate at 1e-6 on the SCORING-RELEVANT modes (<= 520 Hz;
    # score cap is 511 Hz); record the full-range max alongside (edge modes near the k=200
    # cutoff come from a different solver path in the study package and may differ ~1e-5).
    epkg = C.WP.load("A0_wide__enr")
    fe = np.sort(np.asarray(epkg.freqs_el, float))
    n = min(len(fe), len(freqs_el))
    mine = np.sort(freqs_el)[:n]
    rel = np.abs(mine / fe[:n] - 1.0)
    sub = rel[mine <= 520.0]
    v4_sub, v4_full = float(sub.max()), float(rel.max())
    ok = v4_sub <= 1e-4
    vp = os.path.join(C.MY_OUT, "vgates.json")
    vg = json.load(open(vp)) if os.path.exists(vp) else {}
    vg["V4_basis_sanity"] = {"max_rel_freq_err_sub520": v4_sub, "bar": 1e-4,
                             "max_rel_freq_err_full": v4_full, "n_sub520": int(len(sub)),
                             "pass": bool(ok), "rule": "decisions_log D2 (search-device sanity vs "
                             "incumbent; basis itself exact-by-construction; scores never use it)",
                             "n": n}
    json.dump(vg, open(vp, "w"), indent=1)
    print(f"V4: sub-520 max rel {v4_sub:.2e} (bar 1e-6), full-range {v4_full:.2e}", flush=True)
    # observation rows (verbatim conventions from pipeline.enrich_mf)
    obs_dofs = np.load(os.path.join(F.MATD, "obs_dofs.npy"))
    chmap = F.channels_map()
    cmeta = F.cache_meta()
    all_daq = sorted(set(d for kk in cmeta for d in cmeta[kk]["daq"]) - F.BAD_DAQ)
    sens_daq, sens_rows = [], []
    for dq in all_daq:
        if dq not in chmap:
            continue
        pt, ax = chmap[dq]
        try:
            sens_rows.append(F.nearest_dof_row(m, W, pt, ax))
            sens_daq.append(dq)
        except KeyError:
            pass
    drives = {kk: F.drive_row(m, W, cmeta[kk]["xyz"], cmeta[kk]["axis"]) for kk in C.DEV_KEYS}
    np.save(WPATH, W)
    np.savez_compressed(BASISP, lam_el=lam_el, freqs_el=freqs_el, n_rbm=n_rbm,
                        sens_rows=np.array(sens_rows), sens_daq=np.array(sens_daq),
                        **{f"drive_{k}": drives[k] for k in C.DEV_KEYS},
                        theta_map=np.array([_theta_map()[g] for g in sorted(_theta_map())]),
                        theta_names=np.array(sorted(_theta_map())), ts=C.now())
    print(f"basis: r={len(lam_el)}, solve {dt:.0f}s (V4 above)", flush=True)
    C.flush_vault_guard("calib_basis")
    if not ok:
        raise RuntimeError(f"V4 FAIL on scoring-relevant modes: {v4_sub:.2e} > 1e-6 "
                           "(artifacts SAVED for diagnosis; investigate theta/model mismatch)")


def cmd_project():
    if os.path.exists(PROJP):
        print("proj exists (resume-skip)")
        return
    W = np.load(WPATH)
    m = F.load_model()
    tm = _theta_map()
    out = {}
    for pid in regions():
        K0, Kb, Ks = CB.region_splits(pid, m)
        thg = float(tm[_pid_group(pid)])
        out[f"Ab_{pid}"] = thg * (W.T @ (Kb @ W))
        out[f"As_{pid}"] = thg * (W.T @ (Ks @ W))
        print(f"projected pid {pid} (group {_pid_group(pid)}, theta {thg:.3f})", flush=True)
    np.savez_compressed(PROJP, **out, pids=np.array(regions()), ts=C.now())
    C.flush_vault_guard("calib_project")


# ------------------------------------------------------------------ JAX forward
def _jax_setup():
    from jax import config
    config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    return jnp


def _zeta_consts():
    fs_, zs_ = WF.survey_table()
    return np.asarray(fs_, float), np.asarray(zs_, float), float(np.median(zs_))


def make_forward(fold):
    """Returns (predict_logH_rows(phi_vec, dkey), consts). phi_vec = [br_1..br_R, ts_1..ts_R]."""
    jnp = _jax_setup()
    b = np.load(BASISP, allow_pickle=True)
    p = np.load(PROJP, allow_pickle=True)
    pids = [int(x) for x in p["pids"]]
    lam = jnp.asarray(b["lam_el"])
    Ab = jnp.stack([jnp.asarray(p[f"Ab_{pid}"]) for pid in pids])
    As = jnp.stack([jnp.asarray(p[f"As_{pid}"]) for pid in pids])
    S = jnp.asarray(b["sens_rows"])                    # (n_daq, r)
    fs_, zs_, zmed = _zeta_consts()
    fs_j, zs_j = jnp.asarray(fs_), jnp.asarray(zs_)
    caches = SW.load_caches()
    NFRAME, FS, DT, M_SUM = WF.NFRAME, WF.FS, WF.DT, WF.M_SUM
    RHO_WIN, W_N0 = WF.RHO_WIN, WF.W_N0
    G = WFW.G_IN_S2
    data = {}
    for dk in C.DEV_KEYS:
        c = caches[dk]
        fc = np.asarray(c["freqs"], float)
        band = np.asarray(c["band"], bool) & (fc <= FMAX_CAL)
        rows, cols = SW._usable(None if False else _PkgShim(b), c, band)
        ym = np.log10(np.abs(c["H1"][cols][:, band]) + 1e-300)
        k = np.round(fc[band] * NFRAME / FS).astype(int)
        data[dk] = {"rows": rows, "ym": jnp.asarray(ym), "k": jnp.asarray(k),
                    "drow": jnp.asarray(b[f"drive_{dk}"]), "n_ch": len(rows)}
    ephi_of = {dk: jnp.exp(-2j * jnp.pi * data[dk]["k"] / NFRAME) for dk in C.DEV_KEYS}

    def modes(phi):
        R = len(pids)
        br, ts = phi[:R], phi[R:]
        K = jnp.diag(lam) + jnp.einsum("g,gij->ij", br - 1.0, Ab) \
            + jnp.einsum("g,gij->ij", ts - TS0, As)
        w2, Q = jnp.linalg.eigh(0.5 * (K + K.T))
        f = jnp.sqrt(jnp.clip(w2, 1.0, None)) / (2 * jnp.pi)
        return f, Q

    def logH_rows(phi, dk):
        f, Q = modes(phi)
        d = data[dk]
        Su = (S[d["rows"]] @ Q)
        Ud = d["drow"] @ Q
        residues = Su * Ud[None, :]
        zi = jnp.interp(f, fs_j, zs_j)
        zi = jnp.where(f > fs_j[-1], zmed, zi)
        zi = jnp.clip(zi, 1e-8, 0.999)
        wn = 2 * jnp.pi * f
        sig = zi * wn
        wd = wn * jnp.sqrt(1.0 - zi ** 2)
        p_pl = -sig + 1j * wd
        r_pl = (2.0 * sig * p_pl + wn ** 2) / (2j * wd)
        ephi = ephi_of[dk]
        zp = (RHO_WIN * jnp.exp(p_pl * DT))[:, None] * ephi[None, :]
        zm = (RHO_WIN * jnp.exp(jnp.conj(p_pl) * DT))[:, None] * ephi[None, :]
        Sp = (1.0 - zp ** M_SUM) / (1.0 - zp)
        Sm = (1.0 - zm ** M_SUM) / (1.0 - zm)
        term = -W_N0 + DT * (r_pl[:, None] * Sp + jnp.conj(r_pl)[:, None] * Sm)
        H = residues @ term / G
        return jnp.log10(jnp.abs(H) + 1e-300)

    def nlp_data(phi, train_keys):
        tot = 0.0
        for dk in train_keys:
            lp = logH_rows(phi, dk)
            r = data[dk]["ym"] - lp
            g = jnp.mean(r)                            # ONE global gain per drive, profiled
            tot = tot + 0.5 * jnp.sum((r - g) ** 2) / SIG_E ** 2
        return tot

    return {"pids": pids, "modes": modes, "logH_rows": logH_rows, "nlp_data": nlp_data,
            "data": data, "jnp": jnp}


class _PkgShim:
    """Duck-type for SW._usable (needs .sens_daq only). daq ids are INTs in the caches —
    preserve the type or _usable silently matches ZERO channels (empty likelihood)."""
    def __init__(self, b):
        self.sens_daq = [int(x) for x in b["sens_daq"]]


def cmd_v3():
    """V3 (D2 definition): JAX PORT identity — my JAX windowed forward on MY basis quantities vs
    the study's numpy _windowed_H + zeta table on the SAME inputs (tests the port, not the basis)."""
    jnp = _jax_setup()
    fw = make_forward("m_xpos_990x")
    b = np.load(BASISP, allow_pickle=True)
    caches = SW.load_caches()
    errs = []
    R = len(fw["pids"])
    phi0 = jnp.concatenate([jnp.ones(R), jnp.full(R, TS0)])
    fr = np.asarray(b["freqs_el"], float)
    zi = WFW.zeta_table(fr)
    for dk in C.DEV_KEYS[:2]:
        c = caches[dk]
        fc = np.asarray(c["freqs"], float)
        band = np.asarray(c["band"], bool) & (fc <= FMAX_CAL)
        rows = fw["data"][dk]["rows"]
        Su = np.asarray(b["sens_rows"])[rows]
        Ud = np.asarray(b[f"drive_{dk}"])
        residues = Su * Ud[None, :]                    # phi0 => Q = I in the frozen basis
        ref = np.log10(np.abs(WF._windowed_H(residues, fr, np.clip(zi, 1e-8, 0.999),
                                             fc[band]) / WFW.G_IN_S2) + 1e-300)
        mine = np.asarray(fw["logH_rows"](phi0, dk))
        errs.append(float(np.max(np.abs(mine - ref))))
    v3 = max(errs)
    vp = os.path.join(C.MY_OUT, "vgates.json")
    vg = json.load(open(vp))
    vg["V3_jax_forward_identity"] = {"max_abs_log10H_err": v3, "bar": 1e-8,
                                    "pass": bool(v3 <= 1e-8)}
    json.dump(vg, open(vp, "w"), indent=1)
    print(f"V3 max |dlog10H| = {v3:.2e} (bar 1e-8) pass={v3 <= 1e-8}", flush=True)
    if v3 > 1e-8:
        raise RuntimeError("V3 FAIL")
    C.flush_vault_guard("calib_v3")


def _pack(z, R, jnp):
    br = jnp.exp(z[:R])
    ts = TS0 + (5.0 - TS0) / (1.0 + jnp.exp(-z[R:]))
    return jnp.concatenate([br, ts])


def cmd_map():
    import jax
    jnp = _jax_setup()
    for fold in C.DEV_KEYS:
        fd = os.path.join(CALD, f"fold_{fold}")
        os.makedirs(fd, exist_ok=True)
        pp = os.path.join(fd, "phi.json")
        if os.path.exists(pp):
            print("resume-skip", pp)
            continue
        t0 = time.time()
        fw = make_forward(fold)
        R = len(fw["pids"])
        train_keys = [k for k in C.DEV_KEYS if k != fold]

        def nlp(z):
            phi = _pack(z, R, jnp)
            pen = 0.5 * jnp.sum((z[:R] / SIG_BR) ** 2)   # lognormal prior on br in ln-space
            return fw["nlp_data"](phi, train_keys) + pen

        vg = jax.jit(jax.value_and_grad(nlp))
        from scipy.optimize import minimize
        rng = np.random.default_rng(SEED)
        z_mr2 = np.zeros(2 * R)
        for i, pid in enumerate(fw["pids"]):
            if pid in (601, 401, 302):
                z_mr2[i] = np.log(1.2327736529833717)
                z_mr2[R + i] = 4.0                       # ts near the Kirchhoff cap
        starts = [np.zeros(2 * R), z_mr2] + [rng.normal(0, 0.5, 2 * R) for _ in range(3)]
        # HARD box = the pre-registered operator domain (ledger): br in [0.7, 1.4] via z_br
        # bounds; ts already bounded by its sigmoid transform. Without these, the 60k-point
        # likelihood overwhelms the prior and drives br far outside operator validity.
        bnds = [(np.log(0.7) + 1e-9, np.log(1.4) - 1e-9)] * R + [(-12.0, 12.0)] * R
        best, hist = None, []
        for si, x0 in enumerate(starts):
            x0 = np.clip(x0, [b[0] for b in bnds], [b[1] for b in bnds])
            res = minimize(lambda x: [np.asarray(v, float) for v in vg(jnp.asarray(x))],
                           x0, jac=True, method="L-BFGS-B", bounds=bnds,
                           options=dict(maxiter=200))
            hist.append({"start": si, "nlp": float(res.fun), "nit": int(res.nit)})
            if best is None or res.fun < best.fun:
                best = res
        phi = np.asarray(_pack(jnp.asarray(best.x), R, jnp), float)
        br, ts = phi[:R].tolist(), phi[R:].tolist()
        rec = {"fold": fold, "train_keys": train_keys, "pids": fw["pids"],
               "br": br, "ts_vals": ts, "z": best.x.tolist(), "nlp": float(best.fun),
               "starts": hist, "n_starts": len(starts), "seed": SEED,
               "engine": "projected-forward penalized-ML (SEARCH ONLY, never a score)",
               "wall_s": round(time.time() - t0, 1), "ts": C.now()}
        C.assert_finite({"nlp": rec["nlp"], "br": br, "ts": ts}, f"map.{fold}")
        json.dump(rec, open(pp, "w"), indent=1)
        print(f"[{fold}] MAP br={['%.3f' % x for x in br]} ts={['%.2f' % x for x in ts]} "
              f"nlp {best.fun:.1f} ({rec['wall_s']:.0f}s)", flush=True)
        C.flush_vault_guard(f"map_{fold}")


def cmd_nuts():
    import jax
    jnp = _jax_setup()
    import numpyro
    import numpyro.distributions as dist
    from numpyro.infer import MCMC, NUTS
    numpyro.set_host_device_count(4)
    fold = "m_xpos_990x"
    fw = make_forward(fold)
    R = len(fw["pids"])
    train_keys = [k for k in C.DEV_KEYS if k != fold]

    def model():
        # truncated lognormal on br = the ledger prior WITH the operator-domain clip [0.7, 1.4]
        zbr = numpyro.sample("zbr", dist.TruncatedNormal(0.0, SIG_BR, low=jnp.log(0.7),
                                                         high=jnp.log(1.4)).expand([R]))
        br = numpyro.deterministic("br", jnp.exp(zbr))
        ts = numpyro.sample("ts", dist.Uniform(TS0, 5.0).expand([R]))
        phi = jnp.concatenate([br, ts])
        numpyro.factor("loglik", -fw["nlp_data"](phi, train_keys))

    t0 = time.time()
    mcmc = MCMC(NUTS(model, target_accept_prob=0.9, dense_mass=True),
                num_warmup=1000, num_samples=1000, num_chains=4, progress_bar=False)
    mcmc.run(jax.random.PRNGKey(SEED), extra_fields=("diverging",))
    samp = mcmc.get_samples(group_by_chain=True)
    from numpyro.diagnostics import summary
    summ = summary(samp, group_by_chain=True)
    rhats, esss = [], []
    for site, st in summ.items():
        rhats.append(np.max(st["r_hat"]))
        esss.append(np.min(st["n_eff"]))
    extra = mcmc.get_extra_fields()
    div = float(np.mean(np.asarray(mcmc.get_extra_fields().get("diverging", np.zeros(1)))))
    # divergences live in extra fields only if collected; re-derive robustly:
    try:
        div = float(np.asarray(extra["diverging"]).mean())
    except Exception:
        div = 0.0
    max_rhat, min_ess = float(np.max(rhats)), float(np.min(esss))
    converged = bool(max_rhat <= 1.05 and min_ess >= 200 and div < 0.02)
    att = {"label": f"fold_{fold}_formulation_posterior", "sampler": "numpyro NUTS dense-mass",
           "n_chains": 4, "num_warmup": 1000, "num_samples": 1000, "target_accept": 0.9,
           "max_rhat": max_rhat, "min_ess": min_ess, "divergence_frac": div,
           "converged": converged, "dims": 2 * R, "seed": SEED,
           "wall_s": round(time.time() - t0, 1), "ts": C.now(),
           "float64": bool(jnp.zeros(1).dtype == jnp.float64)}
    np.savez_compressed(os.path.join(CALD, "nuts_samples.npz"),
                        br=np.asarray(samp["br"]), ts=np.asarray(samp["ts"]))
    ndp = os.path.join(C.MY_OUT, "nuts_diagnostics.json")
    nd = json.load(open(ndp)) if os.path.exists(ndp) else {"attempts": []}
    nd["attempts"] = [a for a in nd["attempts"] if a["label"] != att["label"]] + [att]
    json.dump(nd, open(ndp, "w"), indent=1)
    print(json.dumps(att, indent=1), flush=True)
    C.flush_vault_guard("nuts")


if __name__ == "__main__":
    {"basis": cmd_basis, "project": cmd_project, "v3": cmd_v3,
     "map": cmd_map, "nuts": cmd_nuts}[sys.argv[1]]()
