# -*- coding: utf-8 -*-
"""Tests of the process-safety study (psp_study.py): network solver, override hooks and joint events."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import HydraTorque_MC as H   # noqa: E402
import psp_study as P        # noqa: E402


def test_network_solver_matches_two_parallel_pipes():
    net = P.Network(perimeter_m=1000, n_ring=2, pumps=((0, 1500.0, 125.0),))
    q = 1000 * P.GPM_M3S
    Hj, Q = net.solve(np.array([0.0, q]))
    r = 10.67 * 500 / (110 ** 1.852 * 0.254 ** 4.871)
    pump = net.links[-1][3]
    assert abs(Hj[0] - (pump["H0"] - pump["a"] * q * q)) < 1e-8
    assert abs((Hj[0] - Hj[1]) - r * (q / 2) ** 1.852) < 1e-8


def test_network_mass_balance_and_monotone_tap_pressure():
    net = P.Network(C=100.0)
    dem = np.zeros(net.nj); dem[4] = 800 * P.GPM_M3S
    p0 = P.tap_curve(net, dem, 9, 0.0)[0]
    p1 = P.tap_curve(net, dem, 9, 500.0)[0]
    assert p1 < p0
    Hj, Q = net.solve(dem)
    pumps = sum(Q[k] for k, l in enumerate(net.links) if l[2] == "pump")
    assert abs(pumps - dem.sum()) < 1e-9


def test_override_hooks_absent_leave_the_model_unchanged():
    S = H.sample_inputs("mix", 20_000, 3)
    r0 = H.evaluate(H.Tool2(), S)
    S2 = dict(S); S2["allow_factor"] = np.ones(S["n"])
    r1 = H.evaluate(H.Tool2(), S2)
    assert np.array_equal(r0["overtorque"], r1["overtorque"]) and np.array_equal(r0["success"], r1["success"])


def test_damage_implies_overtorque_and_joint_metrics_are_consistent():
    S = H.sample_inputs("mix", 30_000, 4)
    r = H.evaluate(H.Tool2(), S)
    assert not np.any(r["damage"] & ~r["overtorque"])
    j = P.joint(r)
    assert j["acceptable"]["p"] <= j["S"]["p"] + 1e-12
    assert j["impairment"]["p"] >= max(j["T"]["p"], j["F"]["p"]) - 1e-12


def test_reserve_rule_prevents_reserve_violation_with_known_reserve():
    cf, _ = P.configs()
    rec = cf["recommended (allowable chart, accumulator, creep, reserve rule)"]
    nd = P.network_draws("D degraded pumping", 20, seed=7)
    S = P.with_network(H.sample_inputs("mix", 5_000, 3), nd, np.random.default_rng(1))
    assert H.evaluate(rec, S)["reserve_viol"].mean() == 0.0
    Su = P.with_network(H.sample_inputs("mix", 5_000, 3), nd, np.random.default_rng(1), known=False)
    assert H.evaluate(rec, Su)["reserve_viol"].mean() > 0.5


def test_analytical_crossover_formula():
    import math
    import psp_v32 as V
    p0, p1, Hh, t0, mu = 0.5, 0.7, 15.0, 4.0, 5.0
    d = V.crossover_analytic(p0, p1, Hh, t0, mu)
    G = lambda t: 1 - math.exp(-t / mu)
    assert abs(p1 * G(Hh - t0 - d) - p0 * G(Hh - t0)) < 1e-12
    assert V.crossover_analytic(0.7, 0.5, Hh, t0, mu) is None


def test_verification_architectures_order_false_isolation():
    import psp_v32 as V
    phys = V.physical(n=8_000, seed=5)
    par = dict(V.PAR)
    fi = {a: V.mix(phys, "derated", a, par, seed=1)["FI"] for a in ("V0", "V2", "V4")}
    assert fi["V0"] > fi["V2"] > fi["V4"]
