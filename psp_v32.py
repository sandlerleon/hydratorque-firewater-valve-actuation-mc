# -*- coding: utf-8 -*-
"""HydraTorque v3.2.0: verification, timing, consequences and common causes in emergency valve isolation (extension of psp_study.py).

Physical outcomes (stroke S, over-torque T, damage D, reserve violation F, actuation time) come from HydraTorque_MC.evaluate on the network scenarios of psp_study,
for the safety-constrained tool and the derated / strict / always deployment rules.  This module adds, on the same draws:

  identity and valve state   A  correct valve operated (wrong valve with probability p_wrong);  slip  motor turns but the stem does not follow (coupling slip);
                             leak  valve at the closed position but not leak-tight;  true isolation  I = S and A and not slip and not leak
  verification architectures V0 operator judgement, V1 motor turn count, V2 independent stem-position sensor, V3 V2 plus valve-identity check,
                             V4 V3 plus process evidence (downstream pressure or flow);  false isolation  FI = not I and V+ ;  a negative indication (V-)
                             triggers one recovery attempt (correct valve, re-engage, re-stroke) if time remains, otherwise the alternative means
  timing                     T_total = T_response + T_deployment + T_actuation + T_verification (+ recovery);  W = T_total <= H (time to escalation)
  consequence event tree     dimensionless expected loss per demand R(policy); Delta R = R(alternative only) - R(policy)
  common cause               a shared emergency-severity variable Z couples response time, deployment time, time window, wrong-valve probability,
                             verification time and the probability of bypassing the deployment rule (Gaussian copula with correlation rho)
  analytical crossover       d* = H - t0 + mu ln[1 - (p0/p1)(1 - exp(-(H - t0)/mu))]  for exponential response time, fixed t0 and H, independent timing

All parameters below are stated assumptions for a concept-stage study; none is a measurement.

    python psp_v32.py            -> results/psp_v32.json, figures/PSP_verification.png, figures/PSP_crossover.png, figures/PSP_phase.png
"""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.stats import norm

import HydraTorque_MC as H
import psp_study as P

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIGD = os.path.join(HERE, "figures")

ARCH = ("V0", "V1", "V2", "V3", "V4")
ARCH_NAME = {"V0": "operator judgement", "V1": "motor turn count", "V2": "stem-position sensor", "V3": "position + identity", "V4": "position + identity + process evidence"}
PAR = dict(
    resp_med=5.0, resp_sig=0.6,            # response time, lognormal (min)
    dep_lo=6.0, dep_hi=14.0,               # deployment (hose, coupling, reaction arm), uniform (min)
    H_med=30.0, H_sig=0.5,                 # time to escalation, lognormal (min); scenario C: H_med_C
    H_med_C=15.0,
    p_wrong=0.02, k_wrong=1.0,             # wrong valve probability at Z = 0, and its log-sensitivity to Z
    p_slip=0.01,                           # coupling slip
    p_leak=0.03, p_leak_legacy=0.10,       # seat leak at the closed position (legacy/seized class higher)
    p_misjudge=0.3,                        # V0: a stalled partial stroke judged complete
    p_count_err=0.02,                      # V1: turn count wrong (backlash, lost counts)
    p_sensor_fc=0.005, p_sensor_fr=0.01,   # V2-V4: sensor false confirmation / false rejection
    p_id_detect=0.98,                      # V3-V4: identity check detects the wrong valve
    p_proc_detect=0.8,                     # V4: process evidence detects a seat leak
    t_ver=dict(V0=0.5, V1=0.5, V2=1.5, V3=3.0, V4=7.0),   # verification time (min) at Z = 0
    k_ver=0.2,                             # log-sensitivity of verification time to Z
    rec=dict(wrong=0.95, slip=0.9, partial=0.5),          # recovery success by failure type
    p_alt=0.5, alt_lo=10.0, alt_hi=40.0,   # alternative isolation: success probability and time (min)
    q_esc=0.5,                             # probability that a failure to isolate in time escalates
    late_frac=0.5,                         # loss of an isolation completed after the window, relative to no isolation
    kappa_FI=0.5,                          # extra loss of a false isolation (no alternative attempted, delayed recognition)
    L_T=0.01, L_D=0.05, L_F=0.10,          # losses of over-torque, stem damage, firefighting impairment (fire present)
    p_bypass=0.05, k_bypass=1.0,           # probability that the deployment rule is bypassed at Z = 0 (refused demand served anyway)
    rho=0.5,                               # common-cause correlation
)
SCN_SEV = {"A normal standby": -1.0, "B moderate firefighting": 0.0, "C major process fire": 1.5, "D degraded pumping": 0.5, "E degraded pumping, reserve unknown": 0.5}


# =============================================================================================== physical layer (from the existing model)
def physical(n=60_000, seed=9090, sigma_verified=0.05, p_degraded=0.3, share_verified=0.6, f_assumed=0.6):
    """per scenario: physical outcomes of the safety-constrained tool and the three deployment decisions (same construction as psp_study.study_rule)"""
    cf, _ = P.configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    rng = np.random.default_rng(seed)
    out = {}
    for i, scn in enumerate(P.SCN_WEIGHTS):
        nd = P.network_draws(scn, 300, seed=seed + 10 * i)
        S = P.with_network(H.sample_inputs("mix", n, seed + 100 + i), nd, np.random.default_rng(seed + 200 + i), known=P.SCENARIOS[scn]["known"])
        fac = np.where(rng.random(n) < p_degraded, rng.uniform(0.6, 0.9, n), 1.0)
        verified = rng.random(n) < share_verified
        S["allow_factor"] = fac
        T_true = S["am"] * S["med"] * np.exp(S["asg"] * S["z_allow"]) * fac
        reserve_ok = P.SCENARIOS[scn]["known"] & (S["Qspare_arr"] >= rec.q_limit_gpm)
        z = np.exp(sigma_verified * rng.standard_normal(n))
        # one evaluation per relief basis: verified -> measured allowable; unverified -> data sheet (always/strict) or derated
        Sv = dict(S); Sv["relief_base_arr"] = np.where(verified, T_true * z, S["am"] * S["med"])
        Sd = dict(S); Sd["relief_base_arr"] = np.where(verified, T_true * z, f_assumed * S["am"] * S["med"])
        rv, rd = H.evaluate(rec, Sv), H.evaluate(rec, Sd)
        legacy = S["med"] >= 2000.0
        out[scn] = dict(
            n=n, legacy=legacy, verified=verified, reserve_ok=reserve_ok, net_j=S["net_j"],
            deploy={"always": np.ones(n, bool), "strict": verified & reserve_ok, "derated": reserve_ok},
            phys={"always": rv, "strict": rv, "derated": rd})
    return out


# =============================================================================================== timing, verification, consequences
def latent(n, rho, rng, scn_shift=0.0, k=6):
    """Gaussian-copula latents: column 0 is the shared severity Z; columns 1..k are correlated with Z by rho"""
    Z = rng.standard_normal(n) + scn_shift
    E = rng.standard_normal((n, k))
    X = math.sqrt(rho) * (Z - scn_shift)[:, None] + math.sqrt(1 - rho) * E
    return Z, X


def outcomes(ph, scn, policy, arch, par, rng, extra_ver=0.0, H_override=None, recover=True, scn_shift=None, simple=None):
    """per-demand outcome classes and losses for one scenario, policy and verification architecture.
    simple: dict(mu, t0, H) -> exponential response, fixed remaining time and window, no common cause (the assumptions of the analytical crossover)"""
    n = ph["n"]
    r = ph["phys"][policy]
    dep = ph["deploy"][policy].copy()
    sev = SCN_SEV[scn] if scn_shift is None else scn_shift
    Z, X = latent(n, par["rho"], rng, sev)
    u = norm.cdf(X)
    # --- common-cause coupled times and human factors (column map: 0 resp, 1 deploy, 2 window, 3 wrong valve, 4 verification, 5 bypass)
    if simple is None:
        t_resp = par["resp_med"] * np.exp(par["resp_sig"] * X[:, 0])
        t_dep = par["dep_lo"] + (par["dep_hi"] - par["dep_lo"]) * u[:, 1]
        Hmed = (par["H_med_C"] if scn.startswith("C") else par["H_med"]) if H_override is None else H_override
        Hwin = Hmed * np.exp(-par["H_sig"] * X[:, 2])
        t_act = np.where(np.isfinite(r["t_min"]), r["t_min"], 1e9)
    else:
        t_resp = rng.exponential(simple["mu"], n)
        t_dep = np.full(n, simple["t0"]); t_act = np.zeros(n)
        Hwin = np.full(n, simple["H"])
    p_wrong = np.minimum(par["p_wrong"] * np.exp(par["k_wrong"] * X[:, 3]), 0.5) if simple is None else np.full(n, par["p_wrong"])
    wrong = rng.random(n) < p_wrong
    slip = rng.random(n) < par["p_slip"]
    leak = rng.random(n) < np.where(ph["legacy"], par["p_leak_legacy"], par["p_leak"])
    t_ver = par["t_ver"][arch] * (np.exp(par["k_ver"] * X[:, 4]) if simple is None else 1.0) + extra_ver
    # --- bypass of the rule under workload: refused demands served anyway
    if policy != "always" and simple is None:
        byp = rng.random(n) < np.minimum(par["p_bypass"] * np.exp(par["k_bypass"] * X[:, 5]), 1.0)
        dep = dep | byp
    S = r["success"]
    T, D, F = r["overtorque"], r["damage"], r["reserve_viol"]
    I = S & ~wrong & ~slip & ~leak
    # --- verification indication
    partial = ~S
    if arch == "V0":
        vpos = (S | (partial & (rng.random(n) < par["p_misjudge"])))
    elif arch == "V1":
        vpos = (S | (partial & (rng.random(n) < par["p_count_err"])))
    else:
        stem_closed = S & ~slip
        fc = rng.random(n) < par["p_sensor_fc"]; fr = rng.random(n) < par["p_sensor_fr"]
        vpos = (stem_closed & ~fr) | (~stem_closed & fc)
        if arch in ("V3", "V4"):
            vpos = vpos & ~(wrong & (rng.random(n) < par["p_id_detect"]))
        if arch == "V4":
            vpos = vpos & ~(leak & (rng.random(n) < par["p_proc_detect"]))
    # --- timing of the first attempt
    t1 = t_resp + t_dep + t_act + t_ver
    # --- recovery after a negative indication
    rec_ok = np.zeros(n, bool); t_rec = np.zeros(n)
    if recover and arch != "V0":
        neg = ~vpos
        p_rec = np.where(wrong, par["rec"]["wrong"], np.where(slip, par["rec"]["slip"], np.where(partial, par["rec"]["partial"], 0.0)))   # a leak is not recoverable by the tool
        rec_ok = neg & (rng.random(n) < p_rec) & ~(leak & ~wrong)
        t_rec = np.where(neg, 0.5 * t_dep + np.where(np.isfinite(t_act), t_act, 0.0) + t_ver, 0.0) if simple is None else np.zeros(n)   # the analytical model charges no time to recovery
    I_final = np.where(rec_ok, ~leak, I)                 # a recovered attempt isolates unless the (correct) valve leaks
    v_final = np.where(rec_ok, True, vpos)
    t_total = t1 + np.where(rec_ok, t_rec, 0.0)
    W = t_total <= Hwin
    # --- alternative isolation for refused demands and detected failures
    alt_dur = par["alt_lo"] + (par["alt_hi"] - par["alt_lo"]) * rng.random(n)
    t_alt_start = np.where(dep, t_total, t_resp)         # refused demand: after the response; detected failure: when the attempt has ended
    alt_ok = (rng.random(n) < par["p_alt"]) & (t_alt_start + alt_dur <= Hwin)
    FI = dep & ~I_final & v_final
    TI = dep & I_final & v_final & W
    LATE = dep & I_final & v_final & ~W
    DETF = dep & ~v_final
    REF = ~dep
    # --- losses
    fire = scn[0] in "BCDE"
    L = np.zeros(n)
    L += np.where(LATE, par["q_esc"] * par["late_frac"], 0.0)
    L += np.where(FI, par["q_esc"] * (1 + par["kappa_FI"]), 0.0)
    L += np.where(DETF | REF, np.where(alt_ok, 0.0, par["q_esc"]), 0.0)
    L += np.where(dep & T & ~D, par["L_T"], 0.0) + np.where(dep & D, par["L_D"], 0.0) + np.where(dep & F, par["L_F"] * (1.0 if fire else 0.3), 0.0)
    return dict(TI=TI.mean(), FI=FI.mean(), LATE=LATE.mean(), DETF=DETF.mean(), REF=REF.mean(), served=dep.mean(), loss=L.mean(),
                W=W[dep].mean() if dep.any() else 0.0, imp=((T | F | D) & dep).mean(), t_total_med=float(np.median(t_total[dep])) if dep.any() else None,
                alt_only=None)


def alt_only_loss(ph, scn, par, rng, H_override=None):
    n = ph["n"]
    Z, X = latent(n, par["rho"], rng, SCN_SEV[scn])
    t_resp = par["resp_med"] * np.exp(par["resp_sig"] * X[:, 0])
    Hmed = (par["H_med_C"] if scn.startswith("C") else par["H_med"]) if H_override is None else H_override
    Hwin = Hmed * np.exp(-par["H_sig"] * X[:, 2])
    alt_t = t_resp + par["alt_lo"] + (par["alt_hi"] - par["alt_lo"]) * rng.random(n)
    ok = (rng.random(n) < par["p_alt"]) & (alt_t <= Hwin)
    return float(np.mean(np.where(ok, 0.0, par["q_esc"]))), float(ok.mean())


def mix(phys, policy, arch, par, seed=0, **kw):
    """scenario-weighted outcome over the five scenarios, with the alternative-only reference on the same seeds"""
    acc = {}
    lref = 0.0; okref = 0.0
    for i, (scn, w) in enumerate(P.SCN_WEIGHTS.items()):
        o = outcomes(phys[scn], scn, policy, arch, par, np.random.default_rng(seed + i), **kw)
        a, ok = alt_only_loss(phys[scn], scn, par, np.random.default_rng(seed + i), kw.get("H_override"))
        for k, v in o.items():
            if isinstance(v, (float, np.floating)):
                acc[k] = acc.get(k, 0.0) + w * float(v)
        lref += w * a; okref += w * ok
    acc["loss_alt_only"] = lref
    acc["dR"] = lref - acc["loss"]
    acc["alt_only_timely"] = okref
    return acc


# =============================================================================================== experiments
def e_architectures(phys, par):
    out = {}
    for pol in ("always", "strict", "derated"):
        out[pol] = {a: mix(phys, pol, a, par, seed=100) for a in ARCH}
    return out


def crossover_analytic(p0, p1, H_, t0, mu):
    if not (H_ > t0 and p1 > p0 > 0):
        return None
    G = 1 - math.exp(-(H_ - t0) / mu)
    arg = 1 - (p0 / p1) * G
    return H_ - t0 + mu * math.log(arg)


def e_crossover(phys, par, scn="B moderate firefighting", mu=5.0, t0=10.0, Hs=(15.0, 20.0, 30.0, 45.0)):
    """(1) simplified model with exactly the analytical assumptions: compare the MC root of B1(d) = B0 with d*; (2) full model: the added verification delay
    at which the timely true-isolation probability of V3 (with recovery) falls to that of V0"""
    ph = phys[scn]
    res = dict(simplified=[], full=[])
    for H_ in Hs:
        simple = dict(mu=mu, t0=t0, H=H_)
        # time-free success probabilities of the two arms (correctly isolated and confirmed)
        p0 = outcomes(ph, scn, "derated", "V0", par, np.random.default_rng(2), simple=dict(mu=mu, t0=0.0, H=1e9), recover=False)["TI"]
        p1 = outcomes(ph, scn, "derated", "V3", par, np.random.default_rng(2), simple=dict(mu=mu, t0=0.0, H=1e9))["TI"]
        # in the analytical model the arms differ only by d: verification and recovery add no time beyond d
        dstar = crossover_analytic(p0, p1, H_, t0, mu)
        ds = np.linspace(0, max(H_ - t0, 1.0), 41)
        B0 = outcomes(ph, scn, "derated", "V0", par, np.random.default_rng(3), simple=dict(mu=mu, t0=t0 - par["t_ver"]["V0"], H=H_), recover=False)["TI"]
        B1 = []
        for d in ds:
            par_ = dict(par); par_["t_ver"] = dict(par["t_ver"]); par_["t_ver"]["V3"] = d
            par_["rec"] = par["rec"]
            o = outcomes(ph, scn, "derated", "V3", par_, np.random.default_rng(3), simple=dict(mu=mu, t0=t0, H=H_), recover=True)
            B1.append(o["TI"])
        B1 = np.array(B1)
        root = None
        for k in range(1, len(ds)):
            if B1[k - 1] >= B0 > B1[k]:
                root = float(ds[k - 1] + (ds[k] - ds[k - 1]) * (B1[k - 1] - B0) / (B1[k - 1] - B1[k]))
                break
        res["simplified"].append(dict(H=H_, p0=p0, p1=p1, d_star=dstar, d_mc=root, B0=B0, B1=B1.tolist(), d=ds.tolist()))
        # full model
        ds2 = np.linspace(0, 30, 31)
        f0 = mix(phys, "derated", "V0", par, seed=7, H_override=H_)["TI"]
        f1 = []
        for d in ds2:
            f1.append(mix(phys, "derated", "V3", par, seed=7, H_override=H_, extra_ver=float(d))["TI"])
        f1 = np.array(f1)
        rootf = None
        for k in range(1, len(ds2)):
            if f1[k - 1] >= f0 > f1[k]:
                rootf = float(ds2[k - 1] + (ds2[k] - ds2[k - 1]) * (f1[k - 1] - f0) / (f1[k - 1] - f1[k]))
                break
        res["full"].append(dict(H=H_, V0=f0, V3=f1.tolist(), d=ds2.tolist(), d_cross=rootf, V3_at_nominal=f1[0]))
        print("crossover H=%g: analytic %.2f, simplified MC %s, full model %s" % (H_, dstar if dstar else float("nan"), root, rootf), flush=True)
    return res


def e_phase(phys, par, panels=(("V0", 0.5), ("V3", 0.5), ("V3", 0.9)), Hgrid=(5, 10, 15, 20, 30, 45, 60), Pgrid=(0.1, 0.3, 0.5, 0.7, 0.9), n_sets=24, seed=77):
    """classification of (time window, alternative success) cells for derated rule + V3 versus alternative only:
    beneficial: Delta R > 0 in >= 90% of assumption sets and impairment <= 1%; counterproductive: Delta R < 0 in >= 90%; conditional otherwise"""
    rng = np.random.default_rng(seed)
    sets = [dict(kappa_FI=float(rng.uniform(0, 1)), L_F=float(rng.uniform(0.05, 0.3)), q_esc=float(rng.uniform(0.3, 0.8)), p_wrong=float(rng.uniform(0.01, 0.05)),
                 p_leak=float(rng.uniform(0.01, 0.06)), late_frac=float(rng.uniform(0.3, 0.8))) for _ in range(n_sets)]
    out = {}
    for arch, rho in panels:
        grid = []
        for Hm in Hgrid:
            row = []
            for pa in Pgrid:
                dRs, imps = [], []
                for k, s_ in enumerate(sets):
                    par_ = dict(par); par_.update(s_); par_["rho"] = rho; par_["p_alt"] = pa
                    m = mix(phys, "derated", arch, par_, seed=500 + k, H_override=float(Hm))
                    dRs.append(m["dR"]); imps.append(m["imp"])
                dRs = np.array(dRs)
                pos = float(np.mean(dRs > 0))
                cls = "beneficial" if (pos >= 0.9 and max(imps) <= 0.01) else ("counterproductive" if pos <= 0.1 else "conditional")
                row.append(dict(H=Hm, p_alt=pa, dR_median=float(np.median(dRs)), share_positive=pos, imp_max=float(max(imps)), cls=cls))
            grid.append(row)
        out["%s, rho %.1f" % (arch, rho)] = grid
        cnt = {c: sum(1 for row in grid for x in row if x["cls"] == c) for c in ("beneficial", "conditional", "counterproductive")}
        print("phase %s rho=%.1f" % (arch, rho), cnt, flush=True)
    return out


def e_common_cause(phys, par):
    out = {}
    for rho in (0.0, 0.5, 0.9):
        par_ = dict(par); par_["rho"] = rho
        out["%.1f" % rho] = {a: mix(phys, "derated", a, par_, seed=300) for a in ("V0", "V3")}
    return out


def e_screening(par, n=60_000):
    """H4: consequence-aware screening (derated rule plus: do not deploy if the remaining window at the start is estimated to be shorter than the tool's
    deployment, actuation and verification time) against the mechanical-only derated rule, on seeds not used elsewhere"""
    phys_t = physical(n=n, seed=31337)
    out = {}
    for name, extra in (("mechanical-only (derated rule)", None), ("consequence-aware screening", 1)):
        acc = dict(loss=0.0, TI=0.0, FI=0.0, served=0.0, ref_loss=0.0)
        for i, (scn, w) in enumerate(P.SCN_WEIGHTS.items()):
            ph = dict(phys_t[scn]); ph["deploy"] = dict(ph["deploy"])
            if extra:
                # the operator's estimate of the window: the scenario median (major fire: short); the tool needs ~ deployment + median actuation + V3 time
                Hest = par["H_med_C"] if scn.startswith("C") else par["H_med"]
                need = 0.5 * (par["dep_lo"] + par["dep_hi"]) + float(np.nanmedian(np.where(np.isfinite(ph["phys"]["derated"]["t_min"]), ph["phys"]["derated"]["t_min"], np.nan))) + par["t_ver"]["V3"] + par["resp_med"]
                if need > Hest:
                    ph["deploy"]["derated"] = np.zeros(ph["n"], bool)
            o = outcomes(ph, scn, "derated", "V3", par, np.random.default_rng(900 + i))
            a, _ = alt_only_loss(ph, scn, par, np.random.default_rng(900 + i))
            for k in ("loss", "TI", "FI", "served"):
                acc[k] += w * float(o[k])
            acc["ref_loss"] += w * a
        acc["dR"] = acc["ref_loss"] - acc["loss"]
        out[name] = acc
    return out


def e_pilot(targets=(0.01, 0.005, 0.001), ms=(1, 5, 20), rhos=(0.05, 0.1, 0.3), conf=0.95):
    """zero-failure demonstration: trials needed to show P(false isolation) <= target at the given confidence (exact binomial), inflated by the
    design effect 1 + (m - 1) rho for m trials per valve with intraclass correlation rho"""
    rows = []
    for p_ in targets:
        n0 = math.ceil(math.log(1 - conf) / math.log(1 - p_))
        for m in ms:
            for rho in rhos:
                deff = 1 + (m - 1) * rho
                rows.append(dict(target=p_, n_independent=n0, m=m, rho=rho, design_effect=deff, n_trials=math.ceil(n0 * deff), n_valves=math.ceil(n0 * deff / m)))
    return rows


# =============================================================================================== figures
def figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"font.size": 9})
    cols = ["#1f5fa8", "#d1495b", "#2a9d8f", "#e9a03b", "#6c4ab6"]
    A = res["architectures"]["derated"]
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.0))
    x = np.arange(len(ARCH))
    ax[0].bar(x - 0.2, [100 * A[a]["FI"] for a in ARCH], 0.4, color=cols[1], label="false isolation")
    ax[0].bar(x + 0.2, [100 * A[a]["TI"] for a in ARCH], 0.4, color=cols[0], label="timely confirmed isolation")
    ax[0].set_xticks(x); ax[0].set_xticklabels(ARCH); ax[0].set_ylabel("% of isolation demands"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("(a) verification architecture (derated rule)")
    ax[1].bar(x, [A[a]["dR"] for a in ARCH], color=cols[2])
    ax[1].axhline(0, color="k", lw=0.6)
    ax[1].set_xticks(x); ax[1].set_xticklabels(ARCH); ax[1].set_ylabel("reduction of expected loss vs alternative only")
    ax[1].set_title("(b) consequence model")
    fig.tight_layout(); fig.savefig(os.path.join(FIGD, "PSP_verification.png"), dpi=300); plt.close(fig)
    # crossover
    cx = res["crossover"]
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.0))
    for c, r in zip(cols, cx["simplified"]):
        ax[0].plot(r["d"], [100 * b for b in r["B1"]], "-", color=c, label="H = %g min" % r["H"])
        ax[0].axhline(100 * r["B0"], color=c, ls=":", lw=0.8)
        if r["d_star"] is not None:
            ax[0].axvline(r["d_star"], color=c, ls="--", lw=0.8)
    ax[0].set_xlabel("added verification time d, min"); ax[0].set_ylabel("timely confirmed isolation, %"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("(a) simplified model; dashed: analytical d*")
    for c, r in zip(cols, cx["full"]):
        ax[1].plot(r["d"], [100 * b for b in r["V3"]], "-", color=c, label="H = %g min" % r["H"])
        ax[1].axhline(100 * r["V0"], color=c, ls=":", lw=0.8)
    ax[1].set_xlabel("added verification time, min"); ax[1].set_title("(b) full model (V3 vs V0, dotted)"); ax[1].legend(frameon=False, fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FIGD, "PSP_crossover.png"), dpi=300); plt.close(fig)
    # phase maps
    ph = res["phase"]
    keys = list(ph)
    fig, ax = plt.subplots(1, len(keys), figsize=(3.0 * len(keys), 2.9), sharey=True)
    cmap = ListedColormap(["#2a9d8f", "#e9a03b", "#d1495b"])
    code = {"beneficial": 0, "conditional": 1, "counterproductive": 2}
    for a, k in zip(ax, keys):
        g = ph[k]
        M = np.array([[code[x["cls"]] for x in row] for row in g])
        a.imshow(M.T, origin="lower", cmap=cmap, vmin=0, vmax=2, aspect="auto")
        a.set_xticks(range(len(g))); a.set_xticklabels([str(row[0]["H"]) for row in g])
        a.set_yticks(range(len(g[0]))); a.set_yticklabels(["%.1f" % x["p_alt"] for x in g[0]])
        a.set_xlabel("time to escalation, median (min)"); a.set_title(k.replace("rho", "ρ ="))
    ax[0].set_ylabel("alternative isolation success")
    from matplotlib.patches import Patch
    fig.legend([Patch(color="#2a9d8f"), Patch(color="#e9a03b"), Patch(color="#d1495b")], ["beneficial", "conditional", "counterproductive"], loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(os.path.join(FIGD, "PSP_phase.png"), dpi=300); plt.close(fig)


def main(quick=False):
    t0 = time.time()
    n = 15_000 if quick else 60_000
    par = dict(PAR)
    phys = physical(n=n)
    print("physical done %.0f s" % (time.time() - t0), flush=True)
    res = dict(params=par)
    res["architectures"] = e_architectures(phys, par)
    print("architectures", {a: (round(v["TI"], 3), round(v["FI"], 4), round(v["dR"], 4)) for a, v in res["architectures"]["derated"].items()}, flush=True)
    res["crossover"] = e_crossover(phys, par)
    res["common_cause"] = e_common_cause(phys, par)
    print("common cause", {k: {a: (round(x["TI"], 3), round(x["dR"], 4)) for a, x in v.items()} for k, v in res["common_cause"].items()}, flush=True)
    res["phase"] = e_phase(phys, par, n_sets=8 if quick else 24)
    res["screening"] = e_screening(par, n=n)
    print("screening", {k: (round(v["dR"], 4), round(v["TI"], 3), round(v["served"], 3)) for k, v in res["screening"].items()}, flush=True)
    res["pilot"] = e_pilot()
    res["meta"] = dict(version="3.2.0", n=n, seconds=time.time() - t0, quick=quick)
    with open(os.path.join(RES, "psp_v32%s.json" % ("_quick" if quick else "")), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    figures(res)
    print("done %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main(quick=len(sys.argv) > 1 and sys.argv[1] == "quick")
