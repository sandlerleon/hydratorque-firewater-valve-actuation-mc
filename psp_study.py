# -*- coding: utf-8 -*-
"""Process-safety study of firewater-powered emergency valve actuation (Process Safety Progress manuscript, v3.0.0).

Adds to the HydraTorque Monte Carlo model (HydraTorque_MC.py, unchanged except optional per-draw overrides):
  1. joint safety-barrier events evaluated on the SAME draws:  S stroke completed, T allowable stem torque exceeded, F firefighting reserve violated,
     D stem damage;  P_acceptable = P(S and not T and not F and not D),  P_impairment = P(T or F or D);  the product of the marginal probabilities is
     reported for comparison (it assumes independence, which the model does not);
  2. an independent firewater-network model: a looped ring main with two fire pumps, Hazen-Williams pipes and fire-demand nodes, solved by the global
     gradient algorithm (Todini and Pilati 1988, the method of EPANET); it benchmarks the simplified supply model of the earlier study and generates
     five emergency scenarios in which firefighting demand and the need for valve isolation occur together (correlated demand);
  3. verified versus unknown valve condition (degraded stem strength) and relief-setting errors;
  4. an outer loop over the assumed input distributions (parameter uncertainty) around the inner Monte Carlo loop;
  5. a conditional deployment rule evaluated on independent seeds.

    python psp_study.py            -> results/psp.json and figures/PSP_*.png
"""
import json
import math
import os
import sys
import time
from dataclasses import replace

import numpy as np

import HydraTorque_MC as H

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIGD = os.path.join(HERE, "figures")
PSI_M = 0.70307            # metres of water per psi
GPM_M3S = H.GPM_LPM / 1000.0 / 60.0

# =============================================================================================== firewater network (global gradient algorithm)
class Network:
    """Looped firewater ring: n_ring junctions on a rectangle, pipes between consecutive junctions, two pump stations drawing from a tank
    (suction head 0) into opposite junctions.  Units: heads in m, flows in m3/s.  Pump curve: H = H0 (1 - r (Q/Qr)^2) with rated point (Qr, Hr)."""

    def __init__(self, perimeter_m=2000.0, n_ring=12, d_main_m=0.254, C=110.0, pumps=((0, 1500.0, 125.0), (6, 1500.0, 125.0)), shutoff_ratio=1.2):
        self.nj = n_ring
        L = perimeter_m / n_ring
        self.links = []                                  # (from, to, kind, params); node index n_ring = tank (fixed head 0)
        for i in range(n_ring):
            self.links.append((i, (i + 1) % n_ring, "pipe", dict(L=L, d=d_main_m, C=C)))
        self.tank = n_ring
        for node, q_gpm, p_psi in pumps:
            Hr = p_psi * PSI_M; Qr = q_gpm * GPM_M3S
            H0 = shutoff_ratio * Hr
            self.links.append((self.tank, node, "pump", dict(H0=H0, a=(H0 - Hr) / Qr ** 2)))

    def solve(self, demand, tol=1e-7, it=60):
        """demand: (nj,) withdrawals in m3/s; returns junction heads (m) and link flows (m3/s)."""
        nj, links = self.nj, self.links
        m = len(links)
        Q = np.full(m, 0.05)
        A10 = np.zeros((m, nj)); A10t = np.zeros(m)
        for k, (a, b, kind, p) in enumerate(links):
            if a < nj:
                A10[k, a] = -1.0
            else:
                A10t[k] -= 0.0
            if b < nj:
                A10[k, b] = 1.0
        # head-loss convention: h(from) - h(to) = loss(Q); for a pump the "loss" is negative (a head gain)
        H0f = np.zeros(m)                               # fixed head contributions (tank at 0)
        for _ in range(it):
            loss = np.empty(m); dloss = np.empty(m)
            for k, (a, b, kind, p) in enumerate(links):
                q = Q[k]
                if kind == "pipe":
                    r = 10.67 * p["L"] / (p["C"] ** 1.852 * p["d"] ** 4.871)
                    aq = max(abs(q), 1e-6)
                    loss[k] = r * aq ** 0.852 * q
                    dloss[k] = 1.852 * r * aq ** 0.852
                else:
                    qq = max(q, 0.0)
                    loss[k] = -(p["H0"] - p["a"] * qq * q)
                    dloss[k] = max(2.0 * p["a"] * abs(q), 1e-4)
            # GGA: solve for heads H: A21 D^-1 A12 H = -(A21 D^-1 (loss - D Q) ... ) ; written with A = -A10 (incidence: +1 at 'from')
            Dinv = 1.0 / dloss
            Ainc = -A10                                   # +1 at from, -1 at to (junction columns)
            # link equation: H_from - H_to = loss(Q)  ->  linearised: Ainc H + (tank terms) = loss + dloss (Qn - Q)
            # continuity: Ainc^T Q = -demand  (outflow from a junction through links where it is 'from' ... sign handled below)
            rhs_link = loss - dloss * Q                   # loss(Qn) ~= rhs_link + dloss Qn
            # Qn = Dinv (Ainc H - rhs_link);  continuity  sum_in - sum_out = demand  <=>  -Ainc^T Qn = demand
            M = Ainc.T @ (Dinv[:, None] * Ainc)
            b = Ainc.T @ (Dinv * rhs_link) - demand
            Hj = np.linalg.solve(M, b)
            Qn = Dinv * (Ainc @ Hj - rhs_link)
            if np.max(np.abs(Qn - Q)) < tol:
                Q = Qn
                break
            Q = 0.5 * Q + 0.5 * Qn if _ < 5 else Qn
        return Hj, Q


def tap_curve(net, demand, tap, q_tool_gpm, lateral_m=50.0, d_lat_m=0.152, C=110.0):
    """pressure (psi) at the tool connection when the tool draws q_tool_gpm through a hydrant lateral at junction `tap`"""
    d = demand.copy(); d[tap] += q_tool_gpm * GPM_M3S
    Hj, _ = net.solve(d)
    r = 10.67 * lateral_m / (C ** 1.852 * d_lat_m ** 4.871)
    return (Hj[tap] - r * (q_tool_gpm * GPM_M3S) ** 1.852) / PSI_M, Hj / PSI_M


def spare_flow(net, demand, tap, fire_nodes, p_req_psi=65.0, p_pump_max=1.5):
    """largest added withdrawal at `tap` (gpm) that keeps every fire-demand node at or above p_req_psi; 0 if already violated"""
    def ok(q):
        d = demand.copy(); d[tap] += q * GPM_M3S
        Hj, Q = net.solve(d)
        return np.all(Hj[fire_nodes] / PSI_M >= p_req_psi) if len(fire_nodes) else np.all(Hj / PSI_M >= p_req_psi)
    if not ok(0.0):
        return 0.0
    lo, hi = 0.0, 4000.0
    if ok(hi):
        return hi
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


Q_DESIGN_GPM = 2500.0     # design fire flow that the network must remain able to deliver (assumed), gpm
P_REQ_PSI = 100.0         # minimum pressure at the fire-demand nodes while delivering it (assumed), psi

SCENARIOS = {
    "A normal standby": dict(fire_gpm=(0, 0), n_fire=0, pump_factor=(1.0, 1.0), one_pump_out=0.0, known=True),
    "B moderate firefighting": dict(fire_gpm=(500, 1000), n_fire=2, pump_factor=(1.0, 1.0), one_pump_out=0.0, known=True),
    "C major process fire": dict(fire_gpm=(1500, 3000), n_fire=3, pump_factor=(1.0, 1.0), one_pump_out=0.0, known=True),
    "D degraded pumping": dict(fire_gpm=(500, 1000), n_fire=2, pump_factor=(0.6, 0.85), one_pump_out=0.5, known=True),
    "E degraded pumping, reserve unknown": dict(fire_gpm=(500, 1000), n_fire=2, pump_factor=(0.6, 0.85), one_pump_out=0.5, known=False),
}


def _protected(net, fire_nodes, current_gpm, rng):
    """demand vector that the reserve must protect: the larger of the current fire flow and the design fire flow, at the current fire nodes
    (at standby: two random nodes, i.e. a design fire at an unknown location)"""
    nodes = list(fire_nodes) if len(fire_nodes) else list(rng.choice(net.nj, 2, replace=False))
    q = max(current_gpm, Q_DESIGN_GPM)
    d = np.zeros(net.nj)
    for f in nodes:
        d[f] = q / len(nodes) * GPM_M3S
    return d, nodes


def network_draws(scn, n_net=300, seed=0, p_req=P_REQ_PSI):
    """per network realisation: static tap pressure with the current fire demand flowing (psi), flow at a 20 psi residual (gpm), true spare flow (gpm:
    extra withdrawal at the tap that still lets the network deliver the protected demand at p_req), and the spare flow an operator would assume from
    standby conditions with all pumps at rated capacity"""
    rng = np.random.default_rng(seed)
    cfg = SCENARIOS[scn]
    out = {k: np.empty(n_net) for k in ("Ps", "Qa", "Qspare", "Qspare_standby", "C", "fire_total")}
    for k in range(n_net):
        C = rng.uniform(80, 130)
        pf = rng.uniform(*cfg["pump_factor"])
        out_pump = rng.random() < cfg["one_pump_out"]
        pumps = [(0, 1500.0 * pf, 125.0 * pf), (6, 1500.0 * pf, 125.0 * pf)]
        if out_pump:
            pumps = pumps[:1]
        net = Network(C=C, pumps=pumps)
        tap = int(rng.integers(net.nj))
        others = [i for i in range(net.nj) if i != tap]
        fire_nodes = list(rng.choice(others, cfg["n_fire"], replace=False)) if cfg["n_fire"] else []
        tot = rng.uniform(*cfg["fire_gpm"]) if cfg["n_fire"] else 0.0
        dem = np.zeros(net.nj)
        for fn in fire_nodes:
            dem[fn] = tot / len(fire_nodes) * GPM_M3S
        ps0, _ = tap_curve(net, dem, tap, 0.0)
        lo, hi = 0.0, 6000.0
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if tap_curve(net, dem, tap, mid)[0] >= H.P_RESID else (lo, mid)
        qa = lo
        prot, pnodes = _protected(net, fire_nodes, tot, rng)
        qs = spare_flow(net, prot, tap, pnodes, p_req)
        net_full = Network(C=C)
        prot0, pnodes0 = _protected(net_full, [], 0.0, rng)
        qs0 = spare_flow(net_full, prot0, tap, pnodes0, p_req)
        out["Ps"][k], out["Qa"][k], out["Qspare"][k], out["Qspare_standby"][k], out["C"][k], out["fire_total"][k] = ps0, max(qa, 1.0), qs, qs0, C, tot
    return out


def benchmark(n_cases=60, seed=11):
    """simplified flow-test curve P = Ps - (Ps - 20)(Q/Qa)^1.85 (the supply model of the earlier study, with Ps and Qa taken from the network)
    against the network solution at the tap, at standby and with two fire-demand nodes drawing 750 gpm in total"""
    rng = np.random.default_rng(seed)
    errs = {"standby": [], "moderate demand": []}
    curves = []
    for k in range(n_cases):
        case = "standby" if k % 2 == 0 else "moderate demand"
        net = Network(C=rng.uniform(80, 130))
        tap = int(rng.integers(net.nj))
        dem = np.zeros(net.nj)
        if case != "standby":
            for f in rng.choice([i for i in range(net.nj) if i != tap], 2, replace=False):
                dem[f] = 375 * GPM_M3S
        ps0 = tap_curve(net, dem, tap, 0.0)[0]
        lo, hi = 0.0, 6000.0
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if tap_curve(net, dem, tap, mid)[0] >= H.P_RESID else (lo, mid)
        qa = lo
        qs = np.linspace(0, 0.9 * qa, 10)
        pn = np.array([tap_curve(net, dem, tap, q)[0] for q in qs])
        ps = ps0 - (ps0 - H.P_RESID) * (qs / qa) ** H.N_FLOW
        errs[case].append(float(np.max(np.abs(pn - ps)) / ps0))
        if k < 4:
            curves.append(dict(q=qs.tolist(), network=pn.tolist(), simplified=ps.tolist(), case=case, Ps=ps0, Qa=qa))
    allv = errs["standby"] + errs["moderate demand"]
    return dict(max_rel_error_median=float(np.median(allv)), max_rel_error_p95=float(np.percentile(allv, 95)), max_rel_error_max=float(np.max(allv)),
                by_case={k: float(np.median(v)) for k, v in errs.items()}, n=n_cases, curves=curves)


# =============================================================================================== joint barrier metrics
def wilson(p, n):
    k = int(round(p * n)); lo, hi = H.wilson(k, n)
    return dict(p=float(p), lo=float(lo), hi=float(hi))


def joint(r):
    n = r["n"]
    S, T, D = r["success"], r["overtorque"], r["damage"]
    F = r["reserve_viol"]
    acc = S & ~T & ~F & ~D
    imp = T | F | D
    out = dict(S=wilson(S.mean(), n), T=wilson(T.mean(), n), F=wilson(F.mean(), n), D=wilson(D.mean(), n), acceptable=wilson(acc.mean(), n), impairment=wilson(imp.mean(), n),
               acceptable_if_independent=float(S.mean() * (1 - T.mean()) * (1 - F.mean()) * (1 - D.mean())),
               impairment_if_independent=float(1 - (1 - T.mean()) * (1 - F.mean()) * (1 - D.mean())),
               P_T_given_S=float(T[S].mean()) if S.any() else None, P_T_given_notS=float(T[~S].mean()) if (~S).any() else None,
               volume_L_median=float(np.nanmedian(r["volume_L"][S])) if S.any() else None, minutes_median=float(np.median(r["t_min"][S])) if S.any() else None,
               flow_gpm_median=float(np.median(r["Q_run"][S])) if S.any() else None)
    return out


def configs():
    R = json.load(open(os.path.join(RES, "results.json")))
    d = R["ci"]["strict"]["allowable|0.75|creep"]["design"]
    rec = H.tool_from(d, "allowable", 0.75)
    return {"baseline (2 x median chart, no reserve rule)": H.Tool2(),
            "recommended (allowable chart, accumulator, creep, reserve rule)": rec,
            "recommended without reserve rule": replace(rec, reserve_rule="none")}, d


def with_network(S, nd, rng, known=True):
    """attach a network realisation to every valve draw (the tool is always on the firewater ring, a shared source)"""
    n = S["n"]
    j = rng.integers(0, len(nd["Ps"]), n)
    S = dict(S)
    S["src"] = np.zeros(n, int)
    S["Ps_arr"] = nd["Ps"][j]
    S["Qa_arr"] = nd["Qa"][j]
    S["Qspare_arr"] = nd["Qspare"][j]
    if not known:
        S["Qspare_known"] = nd["Qspare_standby"][j]
    return S


def study_scenarios(n=100_000, n_net=400, seed=2026):
    cf, _ = configs()
    out = {}
    nets = {}
    for i, scn in enumerate(SCENARIOS):
        t0 = time.time()
        nd = network_draws(scn, n_net, seed=seed + 10 * i)
        nets[scn] = {k: dict(p5=float(np.percentile(v, 5)), p50=float(np.median(v)), p95=float(np.percentile(v, 95))) for k, v in nd.items()}
        S = with_network(H.sample_inputs("mix", n, seed + 100 + i), nd, np.random.default_rng(seed + 200 + i), known=SCENARIOS[scn]["known"])
        out[scn] = {name: joint(H.evaluate(t, S)) for name, t in cf.items()}
        print(scn, "%.0f s" % (time.time() - t0), {k[:12]: round(v["acceptable"]["p"], 3) for k, v in out[scn].items()}, flush=True)
    # the simplified supply model of the earlier study, for comparison (mixed sources, assumed spare flow)
    S0 = H.sample_inputs("mix", n, seed + 999)
    out["simplified supply model (earlier study)"] = {name: joint(H.evaluate(t, S0)) for name, t in cf.items()}
    return out, nets


# =============================================================================================== valve condition, relief-setting errors
def study_condition(n=100_000, seed=31, p_degraded=0.3, factor=(0.6, 0.9), sigma_verified=0.05):
    """true stem strength degraded by U(factor) with probability p_degraded (corrosion, prior overload); 'unknown': relief set from the data sheet;
    'verified': relief set from the actual allowable torque measured with relative error sigma_verified"""
    cf, d = configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    nd = network_draws("A normal standby", 300, seed=seed)
    rng = np.random.default_rng(seed + 1)
    S = with_network(H.sample_inputs("mix", n, seed + 2), nd, rng)
    fac = np.where(rng.random(n) < p_degraded, rng.uniform(*factor, n), 1.0)
    T_allow_true = S["am"] * S["med"] * np.exp(S["asg"] * S["z_allow"]) * fac
    out = {}
    out["data sheet, intact stems"] = joint(H.evaluate(rec, S))
    Su = dict(S); Su["allow_factor"] = fac
    out["unknown condition (data sheet setting)"] = joint(H.evaluate(rec, Su))
    Sv = dict(Su); Sv["relief_base_arr"] = T_allow_true * np.exp(sigma_verified * rng.standard_normal(n))
    out["verified condition (measured allowable)"] = joint(H.evaluate(rec, Sv))
    # verified condition also removes the data-sheet scatter of the intact stems
    Sv2 = dict(S); Sv2["relief_base_arr"] = S["am"] * S["med"] * np.exp(S["asg"] * S["z_allow"]) * np.exp(sigma_verified * rng.standard_normal(n))
    out["verified, intact stems"] = joint(H.evaluate(rec, Sv2))
    # relief-setting errors (human factors): with probability p the relief is set 1.5 times too high, or on the 2 x median chart of the baseline tool
    errs = {}
    for p_err in (0.0, 0.01, 0.05, 0.10, 0.20):
        e = rng.random(n) < p_err
        Se = dict(S); Se["relief_base_arr"] = np.where(e, 1.5 * S["am"] * S["med"], S["am"] * S["med"])
        errs["x1.5 setting, p=%.2f" % p_err] = joint(H.evaluate(rec, Se))
        Sm = dict(S)
        # wrong chart: the operator applies the baseline rule (2 x median) to a tool whose multiplier refers to the allowable torque
        Sm["relief_base_arr"] = np.where(e, (2.0 / rec.relief_mult) * S["med"], S["am"] * S["med"])
        errs["wrong chart, p=%.2f" % p_err] = joint(H.evaluate(rec, Sm))
    out["setting errors"] = errs
    return out


# =============================================================================================== parameter uncertainty (outer loop)
def study_outer(n_outer=150, n_inner=20_000, seed=77):
    cf, _ = configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    rng = np.random.default_rng(seed)
    nd = network_draws("B moderate firefighting", 300, seed=seed)
    rows = []
    for k in range(n_outer):
        lu = lambda lo, hi: float(math.exp(rng.uniform(math.log(lo), math.log(hi))))      # log-uniform, centred on the nominal value 1
        sh = dict(torque_mult=lu(1 / 1.5, 1.5), sigma_add=float(rng.uniform(0.0, 0.15)), allow_mult=float(rng.uniform(0.85, 1.15)),
                  surge_mult=lu(0.5, 2.0), seize_mult=lu(0.5, 2.0), eff_shift=float(rng.uniform(-0.04, 0.04)))
        S = with_network(H.sample_inputs("mix", n_inner, seed + 1000 + k, shift=sh), nd, np.random.default_rng(seed + 5000 + k))
        j = joint(H.evaluate(rec, S))
        rows.append(dict(shift=sh, T=j["T"]["p"], acceptable=j["acceptable"]["p"], impairment=j["impairment"]["p"], S=j["S"]["p"]))
    T = np.array([r["T"] for r in rows]); A = np.array([r["acceptable"] for r in rows]); I = np.array([r["impairment"] for r in rows])
    se_inner = float(np.sqrt(0.01 * 0.99 / n_inner))
    names = list(rows[0]["shift"])
    X = np.array([[r["shift"][k] for k in names] for r in rows])
    prcc = {k: float(v) for k, v in zip(names, H.prcc(X, T))}
    return dict(rows=rows, T=dict(p5=float(np.percentile(T, 5)), p50=float(np.median(T)), p95=float(np.percentile(T, 95)), frac_above_1pct=float(np.mean(T > 0.01))),
                acceptable=dict(p5=float(np.percentile(A, 5)), p50=float(np.median(A)), p95=float(np.percentile(A, 95))),
                impairment=dict(p5=float(np.percentile(I, 5)), p50=float(np.median(I)), p95=float(np.percentile(I, 95))),
                inner_mc_se_at_1pct=se_inner, prcc_T=prcc, n_outer=n_outer, n_inner=n_inner)


# =============================================================================================== conditional deployment rule
SCN_WEIGHTS = {"A normal standby": 0.40, "B moderate firefighting": 0.25, "C major process fire": 0.15, "D degraded pumping": 0.10, "E degraded pumping, reserve unknown": 0.10}


def study_rule(n=100_000, seed=4242, p_degraded=0.3, share_verified=0.6, f_assumed=0.6):
    """Deployment rules, fixed before evaluation and evaluated on seeds used nowhere else, over a mix of the five scenarios:
      always      deploy the firewater tool on every demand (relief from the verified allowable torque where available, else from the data sheet);
      strict      deploy only if (R1) the stem allowable torque is verified and (R2) the spare flow of the network at the time of use is known and at least the
                  tool's flow limit; otherwise use an alternative isolation means (not modelled);
      derated     as strict, but valves whose condition cannot be verified are also served, with the relief set for a stem f_assumed times its data-sheet strength.
    Reported: share of demands served by the tool, P(acceptable | deployed), P(impairment | deployed), and the shares of all demands that end acceptable
    or with an impaired barrier."""
    cf, _ = configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    rng = np.random.default_rng(seed)
    rows = {}
    rules = ("always", "strict", "derated")
    agg = {r: dict(served=0.0, acceptable=0.0, impaired=0.0) for r in rules}
    for i, (scn, w) in enumerate(SCN_WEIGHTS.items()):
        nd = network_draws(scn, 300, seed=seed + 10 * i)
        S = with_network(H.sample_inputs("mix", n, seed + 100 + i), nd, np.random.default_rng(seed + 200 + i), known=SCENARIOS[scn]["known"])
        fac = np.where(rng.random(n) < p_degraded, rng.uniform(0.6, 0.9, n), 1.0)
        verified = rng.random(n) < share_verified
        S["allow_factor"] = fac
        T_true = S["am"] * S["med"] * np.exp(S["asg"] * S["z_allow"]) * fac
        reserve_ok = SCENARIOS[scn]["known"] & (S["Qspare_arr"] >= rec.q_limit_gpm)
        res_r = {}
        for rule in rules:
            Sx = dict(S)
            if rule == "derated":
                Sx["relief_base_arr"] = np.where(verified, T_true * np.exp(0.05 * rng.standard_normal(n)), f_assumed * S["am"] * S["med"])
                deploy = reserve_ok
            else:
                Sx["relief_base_arr"] = np.where(verified, T_true * np.exp(0.05 * rng.standard_normal(n)), S["am"] * S["med"])
                deploy = np.ones(n, bool) if rule == "always" else (verified & reserve_ok)
            r = H.evaluate(rec, Sx)
            acc = r["success"] & ~r["overtorque"] & ~r["reserve_viol"] & ~r["damage"] & deploy
            imp = (r["overtorque"] | r["reserve_viol"] | r["damage"]) & deploy
            res_r[rule] = dict(served=float(deploy.mean()), acceptable=float(acc.mean()), impaired=float(imp.mean()),
                               acceptable_given_deployed=float(acc[deploy].mean()) if deploy.any() else None, impaired_given_deployed=float(imp[deploy].mean()) if deploy.any() else None)
            for k in ("served", "acceptable", "impaired"):
                agg[rule][k] += w * res_r[rule][k]
        rows[scn] = dict(weight=w, **res_r)
    for rule in rules:
        a = agg[rule]
        a["acceptable_given_deployed"] = a["acceptable"] / a["served"] if a["served"] else None
        a["impaired_given_deployed"] = a["impaired"] / a["served"] if a["served"] else None
    return dict(per_scenario=rows, aggregate=agg, p_degraded=p_degraded, share_verified=share_verified, f_assumed=f_assumed, scenario_weights=SCN_WEIGHTS)


# =============================================================================================== stem-strength trade-off (recalibrated relief)
def study_derating(n=100_000, seed=55, factors=(1.0, 0.9, 0.8, 0.7, 0.6, 0.5), target=0.01):
    """If the stem is known to be weaker by factor f, the relief multiplier is lowered until the over-torque probability is back at the target;
    the cost is the loss of safe strokes (capability traded for integrity)."""
    cf, _ = configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    nd = network_draws("A normal standby", 300, seed=seed)
    S = with_network(H.sample_inputs("mix", n, seed + 1), nd, np.random.default_rng(seed + 2))
    rows = []
    for f in factors:
        Sf = dict(S); Sf["allow_factor"] = np.full(n, f)
        best = None
        for mult in np.linspace(0.05, rec.relief_mult * 1.3, 60):
            Sf["relief_base_arr"] = S["am"] * S["med"] * f
            j = joint(H.evaluate(replace(rec, relief_mult=float(mult)), Sf))
            if j["T"]["hi"] <= target and (best is None or j["acceptable"]["p"] > best["acceptable"]):
                best = dict(mult=float(mult), acceptable=j["acceptable"]["p"], S=j["S"]["p"], T=j["T"]["p"])
        Sf["relief_base_arr"] = S["am"] * S["med"]
        j0 = joint(H.evaluate(rec, Sf))
        rows.append(dict(factor=f, unchanged_setting=dict(T=j0["T"]["p"], acceptable=j0["acceptable"]["p"]), recalibrated=best))
    return rows


# =============================================================================================== figures
def figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9})
    os.makedirs(FIGD, exist_ok=True)
    cols = ["#1f5fa8", "#d1495b", "#2a9d8f", "#e9a03b", "#6c4ab6"]
    # joint metrics by scenario
    sc = [s for s in SCENARIOS]
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.3), sharey=False)
    names = list(res["scenarios"][sc[0]].keys())
    short = {names[0]: "baseline", names[1]: "safety-constrained", names[2]: "safety-constrained, no reserve rule"}
    for a, met, ttl in ((ax[0], "acceptable", "acceptable intervention"), (ax[1], "T", "allowable stem torque exceeded"), (ax[2], "F", "firefighting reserve violated")):
        for j, nm in enumerate(names):
            v = [100 * res["scenarios"][s][nm][met]["p"] for s in sc]
            a.bar(np.arange(len(sc)) + (j - 1) * 0.27, v, 0.27, color=cols[j], label=short[nm])
        a.set_xticks(range(len(sc))); a.set_xticklabels([s[0] for s in sc]); a.set_title(ttl); a.set_ylabel("% of attempts")
    h, l = ax[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(h, l, frameon=False, fontsize=8, loc="lower center", ncol=3)
    fig.savefig(os.path.join(FIGD, "PSP_scenarios.png"), dpi=300); plt.close(fig)
    # network benchmark
    b = res["benchmark"]["curves"]
    fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.0))
    for c, cv in zip(cols, b[:4]):
        ax[0].plot(cv["q"], cv["network"], "-", color=c); ax[0].plot(cv["q"], cv["simplified"], "--", color=c)
    ax[0].set_xlabel("tool withdrawal, gpm"); ax[0].set_ylabel("pressure at the tool connection, psi"); ax[0].set_title("network (solid) vs flow-test curve (dashed)")
    nets = res["networks"]
    ax[1].bar(range(len(sc)), [nets[s]["Qspare"]["p50"] for s in sc], color=cols[0])
    ax[1].errorbar(range(len(sc)), [nets[s]["Qspare"]["p50"] for s in sc], yerr=[[nets[s]["Qspare"]["p50"] - nets[s]["Qspare"]["p5"] for s in sc], [nets[s]["Qspare"]["p95"] - nets[s]["Qspare"]["p50"] for s in sc]], fmt="none", ecolor="k", capsize=3)
    ax[1].axhline(res["recommended_design"]["q"], color=cols[1], ls="--", lw=1); ax[1].text(4.4, res["recommended_design"]["q"] + 40, "tool flow limit", color=cols[1], fontsize=7, ha="right")
    ax[1].set_xticks(range(len(sc))); ax[1].set_xticklabels([s[0] for s in sc]); ax[1].set_ylabel("spare flow at the tap, gpm (5-50-95%)"); ax[1].set_title("firefighting reserve by scenario")
    fig.tight_layout(); fig.savefig(os.path.join(FIGD, "PSP_network.png"), dpi=300); plt.close(fig)
    # derating trade-off and outer loop
    fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.0))
    dr = res["derating"]
    f = [r["factor"] for r in dr]
    ax[0].plot(f, [100 * r["unchanged_setting"]["T"] for r in dr], "o-", color=cols[1], label="over-torque, data-sheet setting")
    ax[0].plot(f, [100 * r["recalibrated"]["acceptable"] if r["recalibrated"] else np.nan for r in dr], "s-", color=cols[0], label="acceptable, relief recalibrated to 1%")
    ax[0].plot(f, [100 * r["unchanged_setting"]["acceptable"] for r in dr], "^--", color=cols[2], label="acceptable, data-sheet setting")
    ax[0].invert_xaxis(); ax[0].set_xlabel("actual / data-sheet stem strength"); ax[0].set_ylabel("% of attempts"); ax[0].legend(frameon=False, fontsize=6.5)
    o = res["outer"]
    ax[1].hist([100 * r["T"] for r in o["rows"]], bins=30, color=cols[0])
    ax[1].axvline(1.0, color=cols[1], ls="--"); ax[1].set_xlabel("over-torque probability, % (per assumption set)"); ax[1].set_ylabel("assumption sets")
    ax[1].set_title("outer loop over input assumptions")
    fig.tight_layout(); fig.savefig(os.path.join(FIGD, "PSP_condition_uncertainty.png"), dpi=300); plt.close(fig)


def main(quick=False):
    t0 = time.time()
    n = 20_000 if quick else 100_000
    nn = 60 if quick else 400
    res = {}
    _, d = configs()
    res["recommended_design"] = d
    res["benchmark"] = benchmark(20 if quick else 60)
    print("benchmark", res["benchmark"]["max_rel_error_median"], res["benchmark"]["max_rel_error_p95"], flush=True)
    res["scenarios"], res["networks"] = study_scenarios(n, nn)
    res["condition"] = study_condition(n)
    print("condition done", flush=True)
    res["derating"] = study_derating(n // 2)
    print("derating done", flush=True)
    res["outer"] = study_outer(40 if quick else 150, 5000 if quick else 20_000)
    print("outer", res["outer"]["T"], flush=True)
    res["rule"] = study_rule(n)
    print("rule", json.dumps(res["rule"]["aggregate"]), flush=True)
    res["meta"] = dict(version="3.0.0", seconds=time.time() - t0, n=n, n_net=nn, quick=quick)
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "psp%s.json" % ("_quick" if quick else "")), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    figures(res)
    print("done %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main(quick=len(sys.argv) > 1 and sys.argv[1] == "quick")
