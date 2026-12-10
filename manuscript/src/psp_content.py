# -*- coding: utf-8 -*-
"""Content of the Process Safety Progress manuscript (main text PB, supplementary PS).  Every number comes from results/results.json (tool model)
or results/psp.json (process-safety study)."""
import json
import os
import re

from common import R, ROOT, n, pc, pp

P = json.load(open(os.path.join(ROOT, "results", "psp.json"), encoding="utf-8"))
TITLE_PSP = "Risk-Informed Emergency Valve Isolation: Coupling Firewater Availability, Independent Verification and Human Reliability"
PB, PS = [], []
FIG = {}
TAB = {}


def f(key):
    if key not in FIG:
        FIG[key] = len(FIG) + 1
    return "Figure %d" % FIG[key]


def t(key):
    if key not in TAB:
        TAB[key] = len(TAB) + 1
    return "Table %d" % TAB[key]


def p1(x, d=1):
    return pc(x, d)


B0 = R["baseline"]
CI = R["ci"]
ST = CI["strict"]["allowable|0.75|creep"]
D = ST["design"]
SC = P["scenarios"]
NET = P["networks"]
NAMES = list(SC["A normal standby"].keys())
BASE_K, REC_K, NORULE_K = NAMES
SCN = [s for s in SC if s.startswith(("A", "B", "C", "D", "E"))]
COND = P["condition"]
OUT = P["outer"]
RULE = P["rule"]
DER = P["derating"]
BEN = P["benchmark"]
acc_d = {r["factor"]: r for r in DER}
OPT = R["optimization"]
lims = [0.005, 0.01, 0.02, 0.05]
lim_safe = [max(r["safe"] for r in OPT["allowable|0.75|creep"]["designs"] if r["overtorque"] <= lim) for lim in lims]
RV = P["rule_verification"]
V = json.load(open(os.path.join(ROOT, "results", "psp_v32.json"), encoding="utf-8"))
AR = V["architectures"]["derated"]
ARS = V["architectures"]
CX = V["crossover"]
CC = V["common_cause"]
PHM = V["phase"]
SCR = V["screening"]
PIL = V["pilot"]
PAR = V["params"]
BYP = json.load(open(os.path.join(ROOT, "results", "psp_v32_bypass_check.json"), encoding="utf-8"))   # psp_v32_bypass_check.py
cx30 = [r for r in CX["full"] if r["H"] == 30.0][0]
cx15 = [r for r in CX["full"] if r["H"] == 15.0][0]
sim_err = max(abs(r["d_star"] - r["d_mc"]) for r in CX["simplified"] if r["d_star"] is not None and r["d_mc"] is not None)
phc = {k: {c: sum(1 for row in g for x in row if x["cls"] == c) for c in ("beneficial", "conditional", "counterproductive")} for k, g in PHM.items()}
NS = P["network_sensitivity"]
MOC = R["moc"]


def _pct(x):
    """a literal '%%' can only come from a string that was not %-formatted: make it a single percent sign"""
    if isinstance(x, str):
        return x.replace("%%", "%")
    if isinstance(x, (list, tuple)):
        return type(x)(_pct(i) for i in x)
    return x


def _never(x):
    """'never deficient' when no realization was deficient, otherwise 'deficient in at most x of realizations'"""
    return "never deficient" if x == 0 else "deficient in at most %s of realizations" % pc(x, 0)


def _atmost(x):
    return "no intervention" if x == 0 else "at most %s of interventions" % pc(x, 1)


def _rng(xs, d):
    """'a to b', or a single value when the rounded ends coincide"""
    lo, hi = n(min(xs), d), n(max(xs), d)
    return lo if lo == hi else "%s to %s" % (lo, hi)


def A(b):
    PB.append(_pct(b))


def S_(b):
    PS.append(_pct(b))


# ===================================================================================================== front matter
A(("title", TITLE_PSP))
A(("author", "Leon Sandler"))
A(("small", "Independent Researcher, Northbrook, Illinois, USA"))
A(("small", "ORCID: https://orcid.org/0009-0007-4584-808X"))
A(("small", "Correspondence: sandler.leon@gmail.com"))
A(("blank",))
scA = SC["A normal standby"]
A(("h1", "Abstract"))
sE_ = SC["E degraded pumping, reserve unknown"]
A(("p0", "Loss of electrical power or instrument air can prevent the isolation of hazardous inventory. Firewater is an alternative energy source for portable valve operators, but "
          "drawing on it couples safety functions. This study develops a probabilistic framework in which mechanical actuation, firefighting-resource availability, independent valve-state "
          "verification and time-dependent human response are interacting constraints, and applies it to a firewater-powered valve operator coupled to an independent firewater-network "
          "model in five emergency scenarios. A safety-constrained configuration reduced stem over-torque from %s to %s. Healthy networks absorbed the tool's withdrawal; degraded networks "
          "were usually already deficient. Over the modeled scenario mix (derated rule), operator judgment falsely confirmed isolation in %s of demands; independent position and "
          "identity verification reduced this to %s. A derived boundary for the verification delay that offsets its benefit matched simplified simulations within %s min, but in the full model, the tolerable "
          "delay shrank to %s min for a 30-minute escalation window and vanished for a 15-minute window. A conditional deployment rule produced no observed barrier impairment under the "
          "sampled conditions, at reduced coverage. In the model, deployment needs a known reserve, a verified stem torque and verification fast enough for the "
          "escalation window; inputs are assumed and results concept-stage."
          % (p1(scA[BASE_K]["T"]["p"], 0), p1(scA[REC_K]["T"]["p"], 1), p1(AR["V0"]["FI"], 1), p1(AR["V3"]["FI"], 1), n(sim_err, 2), n(cx30["d_cross"], 1))))
A(("h1", "Keywords"))
A(("p0", "Loss prevention; Safety barriers; Value of information; Hydraulic transients; Protective systems"))


# ===================================================================================================== 1 introduction (v3.3: condensed to meet the 7,000-word limit; full text moved to SI Part C)
A(("h1", "1. Introduction"))
A(("p", "Isolating an inventory quickly is one of the most effective ways to stop a release from escalating [@Holmstrom2010; @Grim2015], but large or seized valves may then require torque that "
        "operators cannot apply safely, and portable electric and pneumatic operators depend on the utilities that the event may have removed [@Olsen2024; @YPF2026]. Almost every hazardous "
        "facility owns a pressurized, regularly inspected source of hydraulic power, its firewater system [@Nolan2017; @API2001; @NFPA20; @NFPA25], and a water-hydraulic motor can multiply "
        "torque without electricity or compressed air [@Majdic2019; @Yang2015]. Drawing on it couples safety barriers: the firewater system is itself a protective layer [@CCPS_LOPA; @Dowell1998], "
        "the events that require isolation often require firefighting water, and a torque high enough to free a seized valve can overload its stem, above all through the pressure surge when "
        "the motor stalls [@Ghidaoui2005; @Drago2017]."))
A(("p", "Such dependencies invalidate the multiplication of independent layer failure probabilities [@Sklet2006; @Hollnagel2008; @Khakzad2013; @Landucci2015; @Pitblado2014]. A further "
        "dependency concerns information: a completed stroke is not a confirmed isolation, and the time spent verifying it is time in which the event develops [@Swain1983; @Kirwan1994; "
        "@Howard1966]. This paper addresses a practical question for facilities that consider such an intervention: under which conditions does drawing on firewater to close a valve reduce "
        "risk, and what must be known before it is deployed? The restored barrier, the stem it acts on, the firewater system it draws from and the verification and timing of the isolation "
        "are evaluated on the same simulated events, and the results are condensed into a conditional deployment rule and practical checks (Sections 6 and 7). The inputs are assumed "
        "distributions, and the device has not been built; the results are concept-stage predictions to be tested. The Supplementary Information gives the tool model and design study "
        "(Part A: Supplementary <<PF:A>> and <<PT:A>>), the details of the process-safety study (Part B: <<PT:B>>), and the full methodology and additional results (Part C: <<PT:C>>)."))

# ===================================================================================================== 2 intervention
A(("h1", "2. The intervention"))
A(("p", "The intervention is the closing of a stiff or seized process valve, typically a 12 to 36 in gate, plug or butterfly valve [@Drago2017], during a loss of utilities. Every means of doing so "
        "depends on a resource that may be unavailable in the same event (Supplementary Section C1), and mechanical ignition sources must be assessed for explosive atmospheres [@ISO80079]. "
        "The firewater-powered operator (%s) connects to a hydrant or monitor outlet through a strainer, a flow limiter, a slow-opening shut-off and an inlet relief valve that limits the torque, and "
        "drives a water-hydraulic motor and gearbox whose reaction is taken by an arm clamped to the valve. Two configurations are compared: the baseline concept (200 cc/rev motor, 250:1 "
        "reduction, 60 gpm flow limit, relief at twice the median breakaway torque of the valve class), and a safety-constrained configuration selected in a design study (Supplementary "
        "Section A6.6): %s cc/rev, %s:1, %s gpm, a relief at %s times the nominal allowable stem torque, a hose-side accumulator that absorbs three quarters of the stall "
        "surge, creep flows of %s and %s gpm in the first and last turns, and a flow limited to the known spare flow of the source (the reserve rule)."
        % (f("arch"), n(D["D"]), n(D["R"]), n(D["q"]), n(D["mult"], 2), n(D["cs"]), n(D["ce"]))))
A(("fig", "Fig1_architecture.png", "%s. Firewater-powered valve operator: coupling (strainer, flow limiter, slow-opening shut-off, inlet relief valve, optional accumulator), motor and gearbox, "
        "stem interface and reaction arm." % f("arch"), 6.4))

# ===================================================================================================== 3 hazards
A(("h1", "3. Hazards and safety-barrier interactions"))
A(("p", "A concept-stage hazard analysis in the format of a HAZOP study [@Dunjo2010] identified the deviations that the model must represent (%s). It is a screening by the author, not a "
        "multidisciplinary plant HAZOP. Human factors enter through misread data sheets, a wrong chart, a wrong outlet and decisions under time pressure [@Swain1983; @Idris2020]." % t("haz")))
A(("table", "%s. Preliminary hazard analysis of firewater-powered emergency valve actuation (deviations marked * are quantified)." % t("haz"),
   ["Deviation", "Cause", "Consequence", "Safeguard"],
   [["More torque*", "Relief set too high; surge on stall; efficiency above nominal", "Stem over-torque or damage; valve inoperable", "Relief set from verified allowable torque; accumulator; creep at end of travel"],
    ["Less torque*", "Low supply pressure; hose losses; seized valve", "Valve not isolated", "Alternative isolation means; pre-planned sources"],
    ["More flow*", "Flow limiter absent or set too high", "Firefighting reserve reduced", "Reserve rule: limit flow to verified spare flow"],
    ["Unknown reserve*", "Pump degraded; concurrent fire demand not known", "Reserve violated without detection", "Measure pump status and demand before connection"],
    ["Weaker stem*", "Corrosion, prior overload, wrong data sheet", "Over-torque at a nominally safe setting", "Inspection; derated setting if unverified"],
    ["Wrong setting*", "Chart misread; wrong chart basis", "Over-torque", "Single chart; independent check; locked settings"],
    ["Pressure surge*", "Abrupt stall at end of travel or on a seized valve", "Torque peak; hose or coupling overload", "Accumulator; slow-opening shut-off; creep"],
    ["Reaction-arm failure", "Undersized arm; poor anchorage", "Injury; loss of control", "Rated arm; anchorage check; exclusion zone"],
    ["Loss of firewater pressure", "Pump trip; main break", "Stroke stops mid-travel", "Dedicated source; manual completion plan"],
    ["Wrong valve", "Misidentification under stress", "Unintended isolation", "Positive identification; authorization"],
    ["Ignition source", "Mechanical sparks; hot surfaces", "Ignition of a release", "Assessment against ISO 80079-36"]],
   [1.5, 2.2, 2.0, 2.6], 15))
A(("p", "Each simulated intervention defines four events (%s): S, the stroke is completed within the time limit (isolation restored); T, the peak stem torque exceeds the true allowable torque; "
        "D, it exceeds the damage threshold (1.3 to 2.0 times the allowable torque, so D implies T); and F, the tool draws more than the spare flow of a shared source. The two process-safety "
        "metrics, evaluated jointly on the same draws, are" % f("barriers")))
A(("eq", r"P_{\mathrm{acc}} = P\left(S \cap \bar{T} \cap \bar{F} \cap \bar{D}\right), \qquad P_{\mathrm{imp}} = P\left(T \cup F \cup D\right)", "1"))
A(("p", "the probability that the intervention restores isolation without impairing another barrier and the probability that it impairs one; a failed stroke without T, F or D is a safe "
        "failure. For information, I denotes true isolation (correct valve, stem followed the motor, seat seals), V+ a positive verification indication and W completion, including verification "
        "and any recovery, before the event escalates:"))
A(("eq", r"P_{\mathrm{FI}} = P\left(\bar{I} \cap V^{+}\right), \qquad P_{\mathrm{timely}} = P\left(I \cap V^{+} \cap W\right)", "2"))
A(("p", "false isolation, the most dangerous outcome because the operator stops looking for another means, and timely confirmed isolation."))
A(("fig", "PSP_barriers.png", "%s. Competing safety barriers. The event that requires isolation is correlated with firefighting demand, and the tool shares the firewater supply. Outcome events: "
        "S (isolation restored), T and D (stem over-torque and damage) and F (firefighting reserve violated)." % f("barriers"), 6.4))

# ===================================================================================================== 4 methodology (summary; details in SI Part C)
A(("h1", "4. Modeling approach"))
A(("p", "Each Monte Carlo draw samples a valve (five classes, including legacy valves with a 25%% seizure probability), its breakaway torque and true allowable stem torque, the supply, the hose, "
        "the drive efficiencies, the relief scatter, strainer fouling and the surge parameters. The tool model solves the hydraulic balance for the running flow, the relief-limited stall torque, "
        "the stroke time and water use, and the peak stem torque when the motor stalls [@Ghidaoui2005; @Majdic2021]. All inputs are assumed distributions, and %s draws are used per case. The "
        "tool model and its verification are documented in Supplementary Part A; the methodology summarized here is given in full in Supplementary Part C (Sections C2 and C3)." % n(P["meta"]["n"])))
A(("p", "An independent firewater network model (a 2,000 m ring of 10 in pipe with two 1,500 gpm fire pumps and Hazen-Williams friction, solved by the global gradient algorithm "
        "[@Todini2013; @Rossman2000]) supplies, for each draw, the pressure and the spare flow at the tool's connection: the largest added withdrawal for which the network still delivers the "
        "protected demand, the current fire demand or a 2,500 gpm design fire, at 100 psi [@NFPA20; @NFPA24; @API2001]. %s defines five scenarios; in scenario E, the operator does not know the "
        "reserve. Stem degradation (30%% of stems at 0.6 to 0.9 of their data-sheet strength) and two relief-setting errors are sampled, and an outer loop over %s sets of perturbed input "
        "distributions measures parameter uncertainty [@PateCornell1996; @Aven2016]." % (t("scn"), n(OUT["n_outer"]))))
A(("table", "%s. Emergency scenarios of the firewater network (assumed). Valve isolation is demanded in every scenario; firefighting demand is concurrent." % t("scn"),
   ["Scenario", "Concurrent fire demand", "Fire pumps", "Reserve known to the operator"],
   [["A Normal standby", "none (design fire protected)", "two, rated", "yes"],
    ["B Moderate firefighting", "500–1,000 gpm at 2 junctions", "two, rated", "yes"],
    ["C Major process fire", "1,500–3,000 gpm at 3 junctions", "two, rated", "yes"],
    ["D Degraded pumping", "500–1,000 gpm at 2 junctions", "60–85% capacity; one pump out with probability 0.5", "yes"],
    ["E Degraded pumping, reserve unknown", "as D", "as D", "no (assumes healthy standby)"]],
   [2.3, 2.3, 2.6, 1.6], 16))
A(("p", "Five verification architectures are compared: operator judgment of the completed stroke (V0), a count of motor revolutions (V1), a stem-position sensor (V2), V2 with a check of the "
        "valve's identity (V3), and V3 with process evidence such as downstream pressure (V4). Each detects a different subset of stalled partial strokes, coupling slip, wrong-valve operation and "
        "seat leakage, and each takes time (Supplementary Section C2.5). The time to confirmed isolation (response, deployment, actuation, verification and recovery) is compared with a lognormal "
        "time to escalation H with a median of %s min (%s min in a major fire) [@Kirwan1994]. With an exponential response time of mean μ, a fixed remaining time t0, and success probabilities "
        "p0 without and p1 > p0 with verification that adds a delay d, verification improves timely success only while d is below"
        % (n(PAR["H_med"]), n(PAR["H_med_C"]))))
A(("eq", r"d^{*} = H - t_{0} + \mu \ln\left[1 - \frac{p_{0}}{p_{1}}\left(1 - e^{-(H - t_{0})/\mu}\right)\right]", "3"))
A(("p", "a closed-form instance of the value-of-information trade-off [@Howard1966] derived in Supplementary Section C2.5. Consequences are compared in an event tree with dimensionless losses "
        "[@CCPS_CPQRA; @Andrews2000], where ΔR is the reduction in expected loss relative to relying on the alternative means alone. Common causes are represented by a shared emergency-severity "
        "variable [@Mosleh1998]. Four hypotheses were stated before the runs: H1, verification reduces false isolation; H2, verification has a finite time-benefit crossover that Eq. (3) predicts; "
        "H3, common-cause coupling shrinks the region in which the intervention is beneficial; H4, screening deployment by the available time improves the outcome."))
A(("p", "The surge model reproduces the Joukowsky and Michaud relations in a method-of-characteristics transient solution (Supplementary Section A4.3, <<F:A:A3>>, <<TR:A:S12-S13>>); the "
        "network solver reproduces an analytic solution to machine precision; and the flow-test curve of the tool model reproduces the network pressure at the tool within %s of the static "
        "pressure (median; Supplementary Section C3)." % pc(BEN["max_rel_error_median"], 1)))

# ===================================================================================================== 5 results
A(("h1", "5. Results"))
A(("h2", "5.1 Isolation capability and stem integrity"))
ciB = CI["designs"]["baseline (chart 2x median, no accumulator)"]
A(("p", "With the simplified supply model, the baseline tool completed %s of strokes but exceeded the allowable stem torque in %s (95%% interval %s to %s), mostly through the surge on stall. "
        "The safety-constrained configuration reduced over-torque to %s (%s to %s) and completed %s of strokes without it (Supplementary <<F:A:A5>>). Integrity costs isolation capability: the "
        "best safe-stroke probabilities in the design search were %s, %s, %s and %s for over-torque limits of 0.5%%, 1%%, 2%% and 5%%, respectively. The 1%% limit is an illustrative research constraint, not an "
        "industrial criterion; the trade-off, not a threshold, is the result."
        % (p1(B0["success"]["p"], 1), p1(ciB["p"], 1), p1(ciB["lo"], 1), p1(ciB["hi"], 1), p1(ST["overtorque"], 2), p1(ST["lo"], 2), p1(ST["hi"], 2), p1(ST["safe"], 1),
           p1(lim_safe[0], 1), p1(lim_safe[1], 1), p1(lim_safe[2], 1), p1(lim_safe[3], 1))))
A(("h2", "5.2 Joint outcomes and the firewater system"))
rows = []
for s in SCN:
    for k, lab in ((BASE_K, "baseline"), (REC_K, "constrained")):
        j = SC[s][k]
        rows.append([s.split(" ")[0] + " " + lab, p1(j["S"]["p"], 1), p1(j["T"]["p"], 1), p1(j["F"]["p"], 1), p1(j["acceptable"]["p"], 1), p1(j["impairment"]["p"], 1),
                     n(j["volume_L_median"]) if j["volume_L_median"] else "–", n(j["minutes_median"], 1) if j["minutes_median"] else "–"])
sD, sE = SC["D degraded pumping"], SC["E degraded pumping, reserve unknown"]
sDn = sD[NORULE_K]
ind = [(s, k, SC[s][k]) for s in SCN for k in (BASE_K, REC_K)]
maxe = max(abs(j["acceptable"]["p"] - j["acceptable_if_independent"]) for _, _, j in ind)
A(("p", "The joint outcomes are given in %s and %s. In scenarios A to C, the network kept a large reserve (median spare flow of %s, %s and %s gpm; %s), and the tool's withdrawal of at most %s gpm never "
        "violated it. The baseline and the constrained tool isolated valves acceptably at similar rates (%s and %s in scenario A), but the baseline impaired a barrier, almost always the stem, in "
        "%s of interventions and the constrained tool in %s; the acceptable-intervention probability alone hides the main benefit of the constraint. A concurrent major fire changed the outcomes "
        "little because the tool needs far less pressure and flow than the network provides."
        % (t("joint"), f("scenarios"), n(NET["A normal standby"]["Qspare"]["p50"]), n(NET["B moderate firefighting"]["Qspare"]["p50"]), n(NET["C major process fire"]["Qspare"]["p50"]), f("network"),
           n(D["q"]), p1(SC["A normal standby"][BASE_K]["acceptable"]["p"], 1), p1(SC["A normal standby"][REC_K]["acceptable"]["p"], 1),
           p1(SC["A normal standby"][BASE_K]["impairment"]["p"], 1), p1(SC["A normal standby"][REC_K]["impairment"]["p"], 1))))
A(("p", "With degraded pumping, the network itself was usually deficient: it could not deliver the protected demand at 100 psi in %s of realizations even before the tool was connected. Most "
        "reserve violations therefore occurred in a network that was already failing. The tool by itself turned an adequate network into a deficient network in only %s (scenario D, without the "
        "reserve rule) and %s (E) of interventions, adding a median pressure loss of %s psi (95th percentile %s psi) at the protected junctions (Supplementary <<T:B:S13b>>). Where the operator "
        "knew the reserve (D), the reserve rule cut the tool's flow, and the intervention failed safely (acceptable %s, impairment %s; without the rule, the reserve was exceeded in %s). Where the "
        "reserve was unknown (E), the tool ran, exceeded the reserve in %s of interventions and was acceptable in only %s; it drew a few psi more from a fire-protection barrier that was already "
        "failing, without the operator knowing [@Paschal2022]."
        % (p1(sE[REC_K]["pre_existing_deficiency"], 0), p1(sDn["induced_deficiency"], 1), p1(sE[REC_K]["induced_deficiency"], 1), n(sE[REC_K]["dP_median_psi"], 1), n(sE[REC_K]["dP_p95_psi"], 1),
           p1(sD[REC_K]["acceptable"]["p"], 1), p1(sD[REC_K]["impairment"]["p"], 1), p1(sDn["F"]["p"], 0), p1(sE[REC_K]["F"]["p"], 0), p1(sE[REC_K]["acceptable"]["p"], 1))))
A(("p", "Intervals from a bootstrap over the %s network realizations, which account for the correlation of draws within a realization, are given in Supplementary <<T:B:S13>>; they are narrow "
        "for the stem events and wide for the network events (reserve violation in scenario E, %s to %s). Multiplying the marginal probabilities, as an independence assumption would, misestimated "
        "the acceptable-intervention probability by at most %s percentage points (Supplementary Section C4.1); the dependencies that matter most, supply pressure and reserve following from the "
        "same network state, enter before the outcome events are formed and require a joint simulation."
        % (n(P["meta"]["n_net"]), p1(sE[REC_K]["cluster_ci"]["F"][0], 0), p1(sE[REC_K]["cluster_ci"]["F"][1], 0), pp(maxe, 1))))
A(("table", "%s. Joint outcomes per intervention by scenario (%s draws each): stroke completed (S), stem over-torque (T), reserve violated (F), acceptable intervention and impairment (Eq. 1), "
            "median water used and stroking time of completed strokes. Binomial 95%% intervals, within ±0.3 percentage points, quantify Monte Carlo sampling uncertainty under "
            "independent draws; cluster-bootstrap intervals that account for the shared network realizations are given in Supplementary <<T:B:S13>>." % (t("joint"), n(P["meta"]["n"])),
   ["Scenario, configuration", "S", "T", "F", "Accept-able", "Impair-ment", "Water, L", "Minutes"], rows, [2.1, 0.75, 0.75, 0.75, 1.05, 1.1, 0.9, 0.85], 15))
A(("fig", "PSP_scenarios.png", "%s. Acceptable intervention, stem over-torque and reserve violation by scenario: baseline, safety-constrained, and safety-constrained without the reserve rule."
        % f("scenarios"), 6.6))
A(("fig", "PSP_network.png", "%s. (a) Pressure at the tool connection against the tool's withdrawal: network solution (solid) and flow-test curve of the tool model (dashed) for four realizations. "
        "(b) Spare flow at the tool connection by scenario (median, 5th to 95th percentile) and the tool's flow limit." % f("network"), 6.4))

A(("h2", "5.3 Equipment condition and parameter uncertainty"))
cu, cv, ci0 = COND["unknown condition (data sheet setting)"], COND["verified condition (measured allowable)"], COND["data sheet, intact stems"]
pr = OUT["prcc_T"]
top = sorted(pr.items(), key=lambda kv: -abs(kv[1]))[:3]
lab = {"allow_mult": "stem strength", "eff_shift": "motor and gearbox efficiency", "surge_mult": "surge magnitude", "torque_mult": "breakaway torque", "sigma_add": "torque scatter", "seize_mult": "seizure probability"}
A(("p", "Unverified stem degradation was the largest threat to equipment integrity (%s). With 30%% of stems weakened and the relief set from the data sheet, over-torque rose from %s to %s; "
        "verifying the actual allowable torque removed it (%s) at a cost in isolation (acceptable %s against %s). Keeping over-torque near 1%% for stems at 0.9, 0.7 and 0.5 of their data-sheet "
        "strength reduced acceptable interventions to %s, %s and %s, whereas leaving the setting unchanged gave over-torque of %s, %s and %s, respectively. Relief-setting errors had smaller, proportional effects "
        "(Supplementary <<T:B:S14>>). Across %s sets of input assumptions, the over-torque probability in scenario B had a median of %s (5th and 95th percentiles %s and %s) and exceeded 1%% in %s "
        "of the sets; %s, %s and %s mattered most. The narrow Monte Carlo intervals therefore describe the model, not real facilities. In a one-at-a-time network sensitivity study (Supplementary "
        "<<T:B:S17>>), healthy two-pump networks were %s before the tool was connected, a single-pump network in %s of realizations, and degraded networks in %s "
        "to %s; the conclusion that the network's state matters more than the tool's withdrawal held in every case."
        % (f("cond"), p1(ci0["T"]["p"], 1), p1(cu["T"]["p"], 1), p1(cv["T"]["p"], 2), p1(cv["acceptable"]["p"], 1), p1(cu["acceptable"]["p"], 1),
           p1(acc_d[0.9]["recalibrated"]["acceptable"], 1), p1(acc_d[0.7]["recalibrated"]["acceptable"], 1), p1(acc_d[0.5]["recalibrated"]["acceptable"], 1),
           p1(acc_d[0.9]["unchanged_setting"]["T"], 1), p1(acc_d[0.7]["unchanged_setting"]["T"], 1), p1(acc_d[0.5]["unchanged_setting"]["T"], 1),
           n(OUT["n_outer"]), p1(OUT["T"]["p50"], 2), p1(OUT["T"]["p5"], 2), p1(OUT["T"]["p95"], 1), p1(OUT["T"]["frac_above_1pct"], 0), lab[top[0][0]], lab[top[1][0]], lab[top[2][0]],
           _never(max(NS[c]["B moderate firefighting"]["pre_existing"] for c in NS if c != "single pump")), p1(NS["single pump"]["B moderate firefighting"]["pre_existing"], 0),
           p1(min(NS[c]["D degraded pumping"]["pre_existing"] for c in NS), 0),
           p1(max(NS[c]["D degraded pumping"]["pre_existing"] for c in NS), 0))))
A(("fig", "PSP_condition_uncertainty.png", "%s. (a) Over-torque and acceptable intervention against the true stem strength relative to its data sheet, with the relief at the data-sheet "
        "setting or recalibrated to keep over-torque near 1%%. (b) Over-torque of the safety-constrained configuration for %s sets of input assumptions (dashed: the illustrative 1%% constraint)."
        % (f("cond"), n(OUT["n_outer"])), 6.4))

A(("h2", "5.4 Verification, timing and consequences"))
A(("p", "H1 was supported (%s, %s). Over the scenario mix, operator judgment confirmed isolation falsely in %s of all demands, mostly stalled partial strokes taken as complete; a turn count "
        "reduced this to %s, a stem-position sensor to %s, the identity check to %s and process evidence to %s. Timely confirmed isolation did not follow the same order (highest for the turn "
        "count, %s; lowest for V4, %s) because every minute spent verifying is a minute of the window. The reduction in expected loss ΔR was %s for V0 and %s for V1 to V3. Only V4 "
        "detected seat leaks."
        % (t("archres"), f("verif"), p1(AR["V0"]["FI"], 1), p1(AR["V1"]["FI"], 1), p1(AR["V2"]["FI"], 1), p1(AR["V3"]["FI"], 1), p1(AR["V4"]["FI"], 2), p1(AR["V1"]["TI"], 1),
           p1(AR["V4"]["TI"], 1), n(AR["V0"]["dR"], 3), _rng([AR[a]["dR"] for a in ("V1", "V2", "V3")], 3))))
rowsA = []
for pol, nm in (("always", "Always"), ("strict", "Strict"), ("derated", "Derated")):
    for a in ("V0", "V3", "V4"):
        x = ARS[pol][a]
        rowsA.append(["%s, %s" % (nm, a), p1(x["served"], 1), p1(x["TI"], 1), p1(x["FI"], 2), p1(x["LATE"], 1), p1(x["imp"], 2), n(x["dR"], 3)])
A(("table", "%s. Deployment rule and verification architecture over the scenario mix: shares of all demands served, with timely confirmed isolation, false isolation, late isolation and "
            "barrier impairment, and the reduction of expected loss relative to the alternative alone (dimensionless; larger is better). %s draws per scenario. Includes bypass of the "
            "rule under workload (Section 6)." % (t("archres"), n(V["meta"]["n"])),
   ["Rule, architecture", "Served", "Timely confirmed", "False isolation", "Late", "Impairment", "ΔR"], rowsA, [1.6, 0.9, 1.1, 1.0, 0.8, 1.0, 0.8], 15))
A(("fig", "PSP_verification.png", "%s. (a) False isolation and timely confirmed isolation for the five verification architectures (derated rule, scenario mix). (b) Reduction of the expected "
        "loss relative to the alternative means alone." % f("verif"), 6.4))
A(("p", "H2 was supported in form but not in magnitude (%s). In a simplified simulation with the assumptions of Eq. (3), the delay at which verification stopped paying off agreed with d* within %s "
        "min for windows of 15 to 45 min. In the full model, with variable response, deployment and actuation times, recovery that costs time and common-cause coupling, the tolerable added delay "
        "was %s min for a median window of 30 min and %s min for one of 45 min, and in a 15-minute window, the position-and-identity check was already worse than operator judgment. Within the "
        "modeled scenarios, Eq. (3) therefore overestimated the tolerable verification delay: it is an optimistic estimate, not an established general upper bound, and the gap widens "
        "as the window approaches the time the intervention itself needs."
        % (f("cross"), n(sim_err, 2), n(cx30["d_cross"], 1), n([r for r in CX["full"] if r["H"] == 45.0][0]["d_cross"], 1))))
A(("fig", "PSP_crossover.png", "%s. Value of verification against its time cost. (a) Simplified model with the assumptions of Eq. (3): timely confirmed isolation with verification (solid) "
        "against the added time, without verification (dotted) and the boundary d* (dashed), for four windows. (b) Full model: position-and-identity verification (V3, solid) and operator "
        "judgment (V0, dotted)." % f("cross"), 6.4))
cc0, cc9 = CC["0.0"], CC["0.9"]
A(("p", "H3 and H4 were not supported within the modeled ranges (%s). Raising the common-cause correlation from 0 to 0.9 changed timely confirmed isolation by approximately one percentage point or less "
        "and left the risk-benefit map unchanged. The map instead separates the verification architectures: with operator judgment alone, %s of 35 cells were beneficial, against %s with "
        "position and identity verification, because a false confirmation stops an alternative that would have succeeded. Screening deployment by the estimated time margin lowered ΔR from %s to "
        "%s because, under the assumed weights, even a late attempt was better than relying on the alternative alone. Both negative results depend on the assumed parameters."
        % (f("phase"), phc["V0, rho 0.5"]["beneficial"], phc["V3, rho 0.5"]["beneficial"], n(SCR["mechanical-only (derated rule)"]["dR"], 3), n(SCR["consequence-aware screening"]["dR"], 3))))
A(("fig", "PSP_phase.png", "%s. Risk-benefit maps of the derated rule against the alternative means alone, over the median time to escalation and the success probability of the alternative: "
        "beneficial (expected loss lower in at least 90%% of %s assumption sets and impairment at most 1%%), counterproductive (higher in at least 90%%) or conditional. Panels: V0 and V3 at ρ = 0.5, "
        "and V3 at ρ = 0.9. Illustrative; the boundaries depend on the assumed consequence weights." % (f("phase"), n(24)), 6.6))

# ===================================================================================================== 6 decision framework
ag = RULE["aggregate"]
A(("h1", "6. Conditional deployment rule"))
A(("p", "The results suggest a conditional deployment rule (%s). Firewater should be drawn for valve actuation only if the reserve at the time of use is known (Q1) and covers the tool's flow "
        "limit while the design fire flow remains available (Q2); otherwise a dedicated source, such as a fire truck not needed for fire attack, or another means of isolation is used. The relief "
        "is set from a verified allowable stem torque (Q3); when the stem's condition cannot be verified, the tool is used with a derated setting or not at all. The rule is a proposal for "
        "concept-stage screening and emergency planning, not a validated operating procedure [@CCPS_RBPS; @IEC61511]." % f("decision")))
A(("fig", "PSP_decision.png", "%s. Proposed conditional deployment framework for firewater-powered emergency valve actuation (conceptual; not a validated operating procedure)." % f("decision"), 5.6))
A(("p", "Evaluated on random-number streams used nowhere else, over a mix of the five scenarios with %s of valves verifiable and 30%% of stems degraded (%s), deploying on every demand ended acceptably "
        "in %s of demands but impaired a barrier in %s. The strict rule deployed the tool on %s of demands and was acceptable in %s of deployments, with no observed impairment; the one-sided 95%% "
        "upper bound on impairment per deployment is %s treating draws as independent and %s treating each network realization as one observation (Supplementary <<T:B:S16>>). The derated rule, "
        "which also serves unverified valves with a relief set for a stem at 0.6 of its data-sheet strength, deployed on %s of demands and impaired a barrier in %s of deployments. With "
        "verification errors of 5 to 30%% in the allowable torque, impairment under the strict rule rose from %s to %s of demands (Supplementary <<T:B:S104>>). The rules convert hidden "
        "impairments into explicit refusals that must be met by other means; neither minimizes overall plant risk. A facility with a dedicated fire-truck supply or remote isolation for its "
        "critical valves can afford the strict rule; one without either may prefer the derated rule, which gave about %s more acceptable interventions. %s reports higher "
        "impairment for the same rules (%s and %s of all demands) because the verification and timing model also lets a refused demand be served anyway under workload (rule bypass, "
        "probability %s at nominal severity); re-evaluated without bypass it gives %s and %s, with %s and %s of demands served, consistent with %s."
        % (pc(RULE["share_verified"], 0), t("rule"), p1(ag["always"]["acceptable"], 1), p1(ag["always"]["impaired"], 1), p1(ag["strict"]["served"], 1),
           p1(ag["strict"]["acceptable_given_deployed"], 1), p1(ag["strict"]["ub_draws_given_deployed"], 3), p1(ag["strict"]["ub_clusters_given_deployed"], 2), p1(ag["derated"]["served"], 1),
           p1(ag["derated"]["impaired_given_deployed"], 2), p1(RV["0.05"]["strict"]["impaired"], 3), p1(RV["0.30"]["strict"]["impaired"], 2),
           pc(ag["derated"]["acceptable"] / ag["strict"]["acceptable"] - 1, 0), t("archres"), p1(BYP["strict bypass=0.05"]["imp"], 2), p1(BYP["derated bypass=0.05"]["imp"], 2),
           pc(PAR["p_bypass"], 0), p1(BYP["strict bypass=0.00"]["imp"], 2), p1(BYP["derated bypass=0.00"]["imp"], 3), p1(BYP["strict bypass=0.00"]["served"], 1),
           p1(BYP["derated bypass=0.00"]["served"], 1), t("rule"))))
A(("table", "%s. Deployment rules over the scenario mix (safety-constrained configuration): share of demands served by the tool, acceptable interventions and barrier impairments as shares "
            "of all demands and of deployments." % t("rule"),
   ["Rule", "Served", "Acceptable (all demands)", "Impaired (all demands)", "Acceptable | deployed", "Impaired | deployed"],
   [[nm, p1(ag[k]["served"], 1), p1(ag[k]["acceptable"], 1), p1(ag[k]["impaired"], 2), p1(ag[k]["acceptable_given_deployed"], 1), p1(ag[k]["impaired_given_deployed"], 2)]
    for k, nm in (("always", "Always deploy"), ("strict", "Strict (Q1-Q3)"), ("derated", "Derated (Q1, Q2; derated if Q3 fails)"))],
   [2.6, 0.9, 1.3, 1.3, 1.3, 1.3], 16))

# ===================================================================================================== 7 implications for practice (new in v3.3)
A(("h1", "7. Implications for process safety practice"))
pil = [r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]
A(("p", "For a facility that considers drawing on firewater, or on another shared protective resource, for emergency isolation, the study gives five practical points."))
A(("p", "(i) Judge the intervention by its joint outcome. Ask how often it impairs another barrier, not only how often it succeeds: the two configurations isolated valves at similar rates but "
        "impaired a barrier in %s and %s of interventions."
        % (p1(SC["A normal standby"][BASE_K]["impairment"]["p"], 1), p1(SC["A normal standby"][REC_K]["impairment"]["p"], 1))))
A(("p", "(ii) Establish the state of the firewater system before connecting. Pump status and concurrent demand decide whether a reserve exists; in a degraded network, the tool rarely created a "
        "deficiency but drew, unseen, on one that already existed."))
A(("p", "(iii) Treat stem condition as safety information. Set torque-limiting devices from a verified allowable torque, or derate them; unverified degradation raised over-torque from %s to %s."
        % (p1(ci0["T"]["p"], 1), p1(cu["T"]["p"], 1))))
A(("p", "(iv) Do not equate a completed stroke with isolation. Independent position and identity verification cut false confirmation from %s to %s, but its time must be budgeted against "
        "the escalation window of the scenarios covered: in short windows a slow check costs more than it gains." % (p1(AR["V0"]["FI"], 1), p1(AR["V3"]["FI"], 1))))
A(("p", "(v) Plan validation for clustered trials. Demonstrating a false-isolation probability below 1%% at 95%% confidence with no failures needs %s independent trials. With 20 trials per valve and an "
        "assumed intraclass correlation of 0.1, the design effect raises this to about %s trials, that is %s valves or %s trials in complete sets of 20 (an approximate calculation "
        "[@Kish1965; @Clopper1934]; Supplementary <<T:B:S105>>)."
        % (n([r for r in PIL if r["target"] == 0.01 and r["m"] == 1][0]["n_independent"]), n(pil["n_trials"]), n(pil["n_valves"]), n(pil["n_valves"] * 20))))
A(("p", "The same joint assessment applies to other interventions that share resources with protective systems."))

# ===================================================================================================== 8 limitations
A(("h1", "8. Limitations"))
A(("p", "All valve, stem, supply and network inputs are assumed distributions, and the network is a single representative ring, not a particular facility. The surge model is a conservative "
        "screening model verified against a transient solution but not against measurements; relief-valve dynamics and human error beyond two setting errors are not modeled "
        "[@Bukowski2009; @Majdic2021]; the verification, timing and consequence layer uses assumed probabilities, times and dimensionless losses; and the device has not been built. The 1%% "
        "over-torque constraint is illustrative, and the deployment rule was evaluated within the same model, which is a check of consistency, not a validation [@Apostolakis2004; @Aven2016]. "
        "Testable predictions with the observations that would falsify them are listed in Supplementary <<T:B:S106>>."))

# ===================================================================================================== 9 conclusions
A(("h1", "9. Conclusions"))
A(("p", "An emergency intervention that draws on a protective system must be judged by the probability that it restores one barrier without impairing another, evaluated jointly. For "
        "firewater-powered valve actuation, the simulations under assumed inputs indicate that a safety-constrained tool rarely overloads stems and does not threaten the reserve of a healthy "
        "network; that unverified stem condition and an unknown reserve are the main hidden hazards; and that a completed stroke is not a confirmed isolation, with the value of verification "
        "bounded by time and Eq. (3) giving an optimistic estimate of the tolerable verification delay. A conditional rule that requires a known reserve and verified equipment condition produced no observed impairment at reduced coverage. "
        "The numbers are concept-stage predictions to be tested."))

# ===================================================================================================== back matter
A(("h1", "Acknowledgments"))
A(("p0", "None."))
A(("h1", "Funding"))
A(("p0", "This research received no external funding."))
A(("h1", "Conflict of interest"))
A(("p0", "The author declares no conflict of interest."))
A(("h1", "Data availability statement"))
A(("p0", "The simulation code, input distributions, random seeds, result files and figure scripts are openly available at https://github.com/sandlerleon/hydratorque-firewater-valve-actuation-mc "
         "(release v3.2.1, MIT license) and archived on Zenodo under the concept DOI https://doi.org/10.5281/zenodo.23969346 (version 3.2.1); running HydraTorque_MC.py, psp_study.py and "
         "psp_v32.py, in that order, regenerates every number of this article."))
A(("h1", "Supplementary Information"))
A(("p0", "Additional supporting information is provided in the Supplementary Information file. Part A (tool model, verification and design study; Sections A2 to A15) contains "
         "<<PF:A>> and <<PT:A>>; Part B (process-safety study; Sections B1 to B6) contains <<PT:B>>: network quantities by scenario, joint outcomes of every "
         "configuration with cluster bootstrap intervals, the separation of pre-existing and tool-induced firewater deficiency, valve condition, setting errors and derating, the "
         "outer loop over the input assumptions, deployment rules by scenario with zero-event bounds, and the network sensitivity study. Part C (Sections C1 to C4) gives the full "
         "methodology and additional results summarized in the main text, with <<PT:C>>."))
A(("h1", "Use of artificial intelligence"))
A(("p0", "The author used Claude (Anthropic) to assist with writing and testing the simulation code to the author's specification, with figures and with language editing. The author reviewed "
         "all content and takes full responsibility for it."))
A(("refs",))



# ===================================================================================================== SI Part C (v3.3): full methodology and results moved from the main text
PCB = []


def C_(b):
    PCB.append(_pct(b))


def fm(key):
    return f(key) + " of the main text"


def tm(key):
    return t(key) + " of the main text"


C_(("h2", "C1 Means of operating a stiff or seized valve during a loss of utilities"))
C_(("p", "The intervention considered is the manual or semi-manual closing of a process valve during a loss of utilities, typically a gate, plug or butterfly valve of 12 to 36 inches whose breakaway "
        "torque may be raised by corrosion, packing friction or long inactivity [@Drago2017]. %s compares the means available. None is universally preferable: each depends on a resource that may be "
        "unavailable in the same event, and the comparison is about dependencies, not performance. A non-electrical tool is not automatically suitable for explosive atmospheres; mechanical ignition "
        "sources must be assessed against the applicable requirements [@ISO80079]." % "Table S101"))
C_(("table", "%s. Means of operating a stiff or seized valve during a loss of utilities, by their dependencies (qualitative, author's assessment)." % "Table S101",
   ["Means", "Depends on", "Principal safety consideration", "Preferable when"],
   [["Manual (handwheel, extension, cheater bar)", "Operator effort and access", "Limited torque; operator exposure near the release; uncontrolled force", "Small valves, low breakaway torque, safe access"],
    ["Portable battery-electric operator", "Charged batteries", "Charging logistics; hazardous-area certification", "Moderate torque, short strokes"],
    ["Portable pneumatic operator", "Compressed air or bottled gas", "Air supply may be lost with the same event", "Plant air independent of the event"],
    ["Portable hydraulic power unit", "Engine or electric pack", "Deployment time, equipment mass, leakage", "Planned work, high torque"],
    ["Firewater-powered operator (this study)", "Firewater pressure and spare flow", "Competition with firefighting; stem over-torque; surge on stall", "Healthy firewater system with verified reserve"],
    ["Dedicated fire-truck supply", "Pumper availability", "Truck taken from firefighting duty", "Truck available and not needed for fire attack"]],
   [2.3, 1.7, 2.6, 2.1], 16))
C_(("h2", "C2.1 Tool and valve model"))
C_(("p", "Each Monte Carlo draw samples a valve (five classes of gate, butterfly and plug valves, including a class of legacy valves with a 25%% seizure probability), its breakaway torque, its true "
        "allowable stem torque, a supply source, a hose, the efficiencies and leakage of the motor and gearbox, the scatter of the relief set-point, strainer fouling and the parameters of the surge on "
        "stall [@Ghidaoui2005; @Benfer2016; @Majdic2021]. The tool model solves the pressure balance of supply, hose, coupling and motor for the running flow, computes the stall torque limited by the "
        "relief valve, the stroke time and the water used, and computes the peak torque on the stem when the motor stalls at the end of travel or against a valve that does not break free. All inputs "
        "are assumed distributions; none is a measurement, and no published distribution of breakaway torque was found. The model is documented in Part A "
        "(Sections A2 to A15, <<PF:A>> and <<PT:A>>): architecture, equations, input distributions, verification and the effect of each mechanism, the torque limiter, surge, creep, "
        "design space and flow limit, the design study and its robustness, sensitivity, stroking time, water use, benchmark tools, preliminary mechanical loads, and further details of "
        "reproduction, model switches, water use, surge, optimization, unequal stem strength, robustness of all designs, the transient check and confidence limits. "
        "All results use %s draws per case unless stated." % n(P["meta"]["n"])))
C_(("h2", "C2.2 Firewater network model and emergency scenarios"))
C_(("p", "In the tool model, the supply at the hydrant is represented by a flow-test curve, $P = P_s - (P_s - 20)(Q/Q_a)^{1.85}$ with static pressure $P_s$ and the flow $Q_a$ at a 20 psi residual "
        "[@NFPA291], and by an assumed distribution of spare flow. To test these simplifications and to represent firefighting demand that occurs together with the need for isolation, an independent "
        "network model was built: a 2,000 m ring main of 10 in pipe with twelve junctions and two fire pumps rated at 1,500 gpm and 125 psi (shut-off at 120%% of rated pressure) at opposite junctions "
        "[@NFPA20; @NFPA24], Hazen-Williams friction with a roughness coefficient between 80 and 130, and the tool connected through a 50 m, 6 in hydrant lateral. The network is solved by the global "
        "gradient algorithm, the method of EPANET [@Todini2013; @Rossman2000], implemented independently and checked against an analytic two-pipe solution to round-off. The firefighting reserve is the "
        "largest additional withdrawal at the tool's connection for which the network can still deliver the protected demand, the larger of the current fire demand and an assumed design fire flow of "
        "2,500 gpm, at 100 psi at the fire-demand junctions [@API2001; @Zhou2020]. The tool's flow is a small fraction of these quantities, so the reserve is threatened only when the network is "
        "already near its capacity."))
C_(("p", "%s defines five scenarios. In each, every valve draw is paired with a random network realization (pipe roughness, pump condition, location of the tool and of the fires), so that the "
        "pressure and flow available to the tool and the reserve it must respect are those of the same event. In scenario E the reserve is unknown to the operator, who assumes the spare flow of a "
        "healthy network at standby; in all other scenarios the operator knows the spare flow and the reserve rule limits the tool's flow to it. The network parameters and the network "
        "quantities in each scenario are given in Section B1 and <<T:B:S12>>." % tm("scn")))
C_(("h2", "C2.3 Valve condition and setting errors"))
C_(("p", "The allowable stem torque is taken from the valve's data sheet with a lognormal scatter of 25%%. To represent unverified degradation, the true strength of a stem is reduced by a factor "
        "between 0.6 and 0.9 with probability 0.3 (corrosion, a prior overload). With unknown condition, the relief is set from the data sheet; with verified condition it is set from the actual "
        "allowable torque, measured with a 5%% error. Two setting errors are modeled: a relief set 1.5 times too high, and the baseline chart (twice the median breakaway torque) applied to the "
        "safety-constrained tool, each with a probability between 0 and 0.2 [@Swain1983]."))
C_(("h2", "C2.4 Uncertainty treatment"))
C_(("p", "Monte Carlo sampling uncertainty is reported as Wilson 95%% intervals. It is small (about ±0.04 percentage points at a probability of 1%% with %s draws) and is not the main uncertainty. "
        "The input distributions themselves are uncertain [@PateCornell1996; @Kiureghian2009; @Aven2016]. An outer loop therefore samples %s sets of assumptions, each a perturbation of the nominal "
        "distributions (breakaway torque and stem strength scaled, torque scatter widened, surge, seizure probability and efficiencies varied; ranges in Section B4), and an inner loop "
        "of %s draws evaluates the safety-constrained tool in scenario B for each set. The spread of the outer loop is the parameter uncertainty of the conclusions."
        % (n(P["meta"]["n"]), n(OUT["n_outer"]), n(OUT["n_inner"]))))


C_(("h2", "C2.5 Verification, timing, consequences and common causes"))
C_(("p", "Five verification architectures are compared (%s): operator judgment of the completed stroke (V0), a count of motor revolutions (V1), an independent stem-position sensor (V2), "
        "V2 with a check of the valve's identity (V3), and V3 with process evidence such as downstream pressure or flow (V4). Each detects a different subset of the failure modes: a stalled "
        "partial stroke (judged complete by an operator in %s of cases), coupling slip (probability %s), a leaking seat at the closed position (%s, or %s for the legacy class) and operation "
        "of the wrong valve (%s at nominal workload). A negative indication triggers one recovery attempt (re-engagement, re-stroke or operation of the correct valve) if time remains; a "
        "leaking seat cannot be recovered by the tool. All of these probabilities are assumptions of this study." % ("Table S102", pc(PAR["p_misjudge"], 0), pc(PAR["p_slip"], 0),
        pc(PAR["p_leak"], 0), pc(PAR["p_leak_legacy"], 0), pc(PAR["p_wrong"], 0))))
C_(("table", "%s. Verification architectures: failure modes each detects and its assumed time at nominal workload." % "Table S102",
   ["Architecture", "Partial stroke", "Coupling slip", "Wrong valve", "Seat leak", "Time, min"],
   [["V0 operator judgment", "70% detected", "no", "no", "no", n(PAR["t_ver"]["V0"], 1)], ["V1 motor turn count", "98% detected", "no", "no", "no", n(PAR["t_ver"]["V1"], 1)],
    ["V2 stem-position sensor", "yes (sensor error 0.5-1%)", "yes", "no", "no", n(PAR["t_ver"]["V2"], 1)], ["V3 position + identity", "yes", "yes", "98% detected", "no", n(PAR["t_ver"]["V3"], 1)],
    ["V4 V3 + process evidence", "yes", "yes", "98% detected", "80% detected", n(PAR["t_ver"]["V4"], 1)]], [2.2, 1.6, 1.0, 1.1, 1.0, 0.8], 15))
C_(("p", "The total time of an intervention is"))
C_(("eq", r"T_{\mathrm{total}} = T_{\mathrm{response}} + T_{\mathrm{deployment}} + T_{\mathrm{actuation}} + T_{\mathrm{verification}} + T_{\mathrm{recovery}}", "C1"))
C_(("p", "with the actuation time taken from the tool model, a lognormal response time (median %s min), a deployment time uniform between %s and %s min, and W = {T_total ≤ H}, where the time "
        "to escalation H is lognormal with a median of %s min (%s min in the major-fire scenario) [@Swain1983; @Kirwan1994]. For an exponential response time with mean μ, a fixed remaining time "
        "t0 and window H, and success probabilities p0 without and p1 > p0 with verification that adds a delay d, the probabilities of timely success are B0 = p0 G(H − t0) and "
        "B1 = p1 G(H − t0 − d) with G(t) = 1 − exp(−t/μ). Verification is worth its delay while B1 > B0, i.e. while d is below"
        % (n(PAR["resp_med"]), n(PAR["dep_lo"]), n(PAR["dep_hi"]), n(PAR["H_med"]), n(PAR["H_med_C"]))))
C_(("eq", r"d^{*} = H - t_{0} + \mu \ln\left[1 - \frac{p_{0}}{p_{1}}\left(1 - e^{-(H - t_{0})/\mu}\right)\right]", "C2"))
C_(("p", "a closed-form instance of the value-of-information trade-off [@Howard1966] under simplifying assumptions (independent timing and success, recovery charged no time). Its value lies in "
        "the structure: d* grows with the window and with the relative gain p1/p0, and falls to zero when the window barely covers the intervention. Section 5.4 of the main text tests it in the full model."))
C_(("p", "Consequences are evaluated by an event tree [@CCPS_CPQRA; @Andrews2000] with dimensionless losses rather than invented costs. A failure to isolate in time escalates with probability "
        "%s (loss 1); an isolation completed after the window carries half of that loss; a false isolation carries an additional %s because no alternative is attempted; a refused demand or a "
        "detected failure turns to an alternative means that succeeds with probability %s within %s to %s min; stem over-torque, damage and firefighting impairment add %s, %s and %s. For a "
        "policy π the expected loss is"
        % (n(PAR["q_esc"], 1), pc(PAR["kappa_FI"], 0), n(PAR["p_alt"], 1), n(PAR["alt_lo"]), n(PAR["alt_hi"]), n(PAR["L_T"], 2), n(PAR["L_D"], 2), n(PAR["L_F"], 2))))
C_(("eq", r"R(\pi) = \sum_{i} P(E_{i} \mid \pi) \sum_{j} P(C_{j} \mid E_{i}, \pi)\, L_{j}, \qquad \Delta R = R_{\mathrm{alternative}} - R(\pi)", "C3"))
C_(("p", "and ΔR > 0 is a modeled reduction of expected loss relative to relying on the alternative alone. Common causes [@Mosleh1998] are represented by a shared emergency-severity variable "
        "Z, shifted by scenario, that is coupled through a Gaussian copula with correlation ρ (nominal %s) to the response and deployment times, the time to escalation, the probability of "
        "operating the wrong valve, the verification time and the probability that a refused demand is served anyway (rule bypass under workload, %s at nominal severity). Four hypotheses "
        "were stated before the experiments were run: H1, independent verification reduces false isolation; H2, verification has a finite time-benefit crossover that the analytical boundary "
        "predicts; H3, common-cause coupling shrinks the region in which the intervention is beneficial; H4, screening deployment by the available time improves the modeled outcome relative "
        "to the mechanical-only derated rule." % (n(PAR["rho"], 1), pc(PAR["p_bypass"], 0))))

C_(("h2", "C3 Verification of the models"))
mo = [r for r in MOC["classical"]]
dev = max(abs(r["moc"] - r["classical"]) / r["classical"] for r in mo)
C_(("p", "Four checks support the model. (i) The surge model reproduces the Joukowsky and Michaud relations exactly when evaluated by a method-of-characteristics transient solution (largest "
        "relative difference %s), and it was conservative in %s of 300 random cases of the transient comparison (Section A4.3, <<F:A:A3>> and <<TR:A:S12-S13>>). (ii) With every mechanism added to the first-order "
        "concept model switched off, the tool model reproduces that model exactly, and each mechanism was switched on in turn to show its effect. (iii) The network solver reproduces the analytic "
        "solution of two parallel pipes fed by a pump to machine precision. (iv) The flow-test curve of the tool model, with the static pressure and the 20 psi flow taken from the network, reproduces "
        "the pressure computed by the network at the tool connection with a median largest deviation of %s of the static pressure (95th percentile %s; %s cases at standby and during moderate fire "
        "demand). The simplified supply representation is therefore adequate for the pressure at the tool; what the network adds is the reserve and its dependence on the state of the system."
        % (pc(dev, 1) if dev > 1e-6 else "below 0.01%", pc(R["moc"]["compare"]["model_ge_moc"], 0),
           pc(BEN["max_rel_error_median"], 1), pc(BEN["max_rel_error_p95"], 1), n(BEN["n"]))))

C_(("h2", "C4.1 The error of assuming independent barriers"))
ind = [(s, k, SC[s][k]) for s in SCN for k in (BASE_K, REC_K)]
maxe = max(abs(j["acceptable"]["p"] - j["acceptable_if_independent"]) for _, _, j in ind)
C_(("p", "Multiplying the marginal probabilities of S, T, F and D, as an independence assumption would, misestimated the acceptable-intervention probability by at most %s percentage points "
        "across the scenarios. The error was largest where the events are most strongly coupled: in scenario E the product gave %s for the constrained tool against %s computed jointly, and for the "
        "baseline the product overestimated impairment by about %s percentage points in scenario A because over-torque and stem damage are nested events. The dependencies that matter most, however, "
        "enter before the outcome events are formed: the supply pressure and the reserve both follow from the state of the same network, and only a joint simulation represents that."
        % (pp(maxe, 1), p1(sE[REC_K]["acceptable_if_independent"], 1), p1(sE[REC_K]["acceptable"]["p"], 1),
           pp(SC["A normal standby"][BASE_K]["impairment_if_independent"] - SC["A normal standby"][BASE_K]["impairment"]["p"], 1))))

C_(("h2", "C4.2 Valve condition and setting errors"))
cu, cv, ci0, cvi = COND["unknown condition (data sheet setting)"], COND["verified condition (measured allowable)"], COND["data sheet, intact stems"], COND["verified, intact stems"]
er = COND["setting errors"]
C_(("p", "Unverified stem degradation was the largest single threat to equipment integrity (%s). With 30%% of stems weakened by up to 40%% and the relief set from the data sheet, over-torque rose "
        "from %s to %s. Verifying the actual allowable torque removed it (%s) at a cost in isolation (acceptable intervention %s against %s), because a weaker stem must be given a lower relief. The "
        "trade-off is steep: recalibrating the relief to keep over-torque near 1%% for a stem at 0.9, 0.7 and 0.5 times its data-sheet strength reduced acceptable interventions to %s, %s and %s, "
        "whereas leaving the setting unchanged gave over-torque probabilities of %s, %s and %s (%s). Maintaining the same nominal safety constraint as equipment degrades costs isolation capability; "
        "not maintaining it costs equipment. Setting errors had a smaller, proportional effect: a relief set 1.5 times too high in 5%%, 10%% and 20%% of interventions raised over-torque to %s, %s and "
        "%s; applying the baseline chart by mistake raised it to %s, %s and %s (<<T:B:S14>>; the derating results for every stem-strength factor are in <<T:B:S15>>)."
        % ("Table S103", p1(ci0["T"]["p"], 1), p1(cu["T"]["p"], 1), p1(cv["T"]["p"], 2), p1(cv["acceptable"]["p"], 1), p1(cu["acceptable"]["p"], 1),
           p1(acc_d[0.9]["recalibrated"]["acceptable"], 1), p1(acc_d[0.7]["recalibrated"]["acceptable"], 1), p1(acc_d[0.5]["recalibrated"]["acceptable"], 1),
           p1(acc_d[0.9]["unchanged_setting"]["T"], 1), p1(acc_d[0.7]["unchanged_setting"]["T"], 1), p1(acc_d[0.5]["unchanged_setting"]["T"], 1), fm("cond"),
           p1(er["x1.5 setting, p=0.05"]["T"]["p"], 1), p1(er["x1.5 setting, p=0.10"]["T"]["p"], 1), p1(er["x1.5 setting, p=0.20"]["T"]["p"], 1),
           p1(er["wrong chart, p=0.05"]["T"]["p"], 1), p1(er["wrong chart, p=0.10"]["T"]["p"], 1), p1(er["wrong chart, p=0.20"]["T"]["p"], 1))))
C_(("table", "%s. Valve condition and relief-setting errors, safety-constrained configuration, scenario A (%s draws)." % ("Table S103", n(P["meta"]["n"])),
   ["Case", "S", "T", "Acceptable", "Impairment"],
   [[k, p1(v["S"]["p"], 1), p1(v["T"]["p"], 2), p1(v["acceptable"]["p"], 1), p1(v["impairment"]["p"], 2)] for k, v in
    [("Intact stems, data-sheet setting", ci0), ("Intact stems, verified setting", cvi), ("Degraded stems, data-sheet setting", cu), ("Degraded stems, verified setting", cv),
     ("Relief 1.5 x too high in 10% of settings", er["x1.5 setting, p=0.10"]), ("Baseline chart applied in 10% of settings", er["wrong chart, p=0.10"])]],
   [3.0, 0.9, 0.9, 1.0, 1.0], 16))

C_(("h2", "C4.3 Parameter uncertainty"))
pr = OUT["prcc_T"]
top = sorted(pr.items(), key=lambda kv: -abs(kv[1]))[:3]
lab = {"allow_mult": "stem strength", "eff_shift": "motor and gearbox efficiency", "surge_mult": "surge magnitude", "torque_mult": "breakaway torque", "sigma_add": "torque scatter", "seize_mult": "seizure probability"}
C_(("p", "Across %s plausible sets of input assumptions, the over-torque probability of the safety-constrained tool in scenario B had a median of %s, with 5th and 95th percentiles of %s and %s; "
        "in %s of the assumption sets it exceeded 1%% (%s). The acceptable-intervention probability ranged from %s to %s. The narrow Monte Carlo intervals of Sections 5.1 to 5.3 of the main text therefore describe "
        "the model under its nominal assumptions, not the uncertainty about real facilities. The assumptions that mattered most were %s (partial rank correlation %s), %s (%s) and %s (%s): the "
        "true strength of the stem and the efficiency of the drive determine how much torque a given relief pressure produces relative to what the stem can carry."
        % (n(OUT["n_outer"]), p1(OUT["T"]["p50"], 2), p1(OUT["T"]["p5"], 2), p1(OUT["T"]["p95"], 1), p1(OUT["T"]["frac_above_1pct"], 0), fm("cond"),
           p1(OUT["acceptable"]["p5"], 0), p1(OUT["acceptable"]["p95"], 0), lab[top[0][0]], n(top[0][1], 2), lab[top[1][0]], n(top[1][1], 2), lab[top[2][0]], n(top[2][1], 2))))
C_(("h2", "C4.4 Sensitivity to the firewater network"))
nb, nd_ = "B moderate firefighting", "D degraded pumping"
worst_b = max(NS, key=lambda c: NS[c][nb]["pre_existing"])
C_(("p", "The conclusions about healthy and degraded networks rest on one representative ring. A one-at-a-time sensitivity study (illustrative research cases, not design "
        "recommendations; %s network realizations and %s valve draws per case) varied the main diameter (8, 10 and 12 in), the protected design flow (2,000, 2,500 and 3,000 gpm), the "
        "required pressure (60, 80 and 100 psi), the ring length (1,000, 2,000 and 3,000 m) and the number of fire pumps (one or two) (<<T:B:S17>>). With healthy pumps and "
        "moderate fire demand, the network with two pumps was %s before the tool was connected, and the tool without the reserve rule "
        "exceeded the reserve in %s; with a single pump it was deficient in %s of realizations even at moderate demand. With degraded pumping the pre-existing deficiency ranged from %s to %s across the cases and governed the reserve outcomes in "
        "every case; the tool's own incremental pressure loss stayed between %s and %s psi (medians). The qualitative conclusion, that the state of the network matters more than the "
        "tool's withdrawal, held across all cases; the quantitative shares depend on the network and must be evaluated for a given facility."
        % (n(120), n(P["meta"]["n"] // 4), _never(max(NS[c][nb]["pre_existing"] for c in NS if c != "single pump")),
           _atmost(max(NS[c][nb]["norule_F"] for c in NS if c != "single pump")), p1(NS["single pump"][nb]["pre_existing"], 0),
           p1(min(NS[c][nd_]["pre_existing"] for c in NS), 0), p1(max(NS[c][nd_]["pre_existing"] for c in NS), 0),
           n(min(NS[c][nd_]["norule_dP_median"] for c in NS), 1), n(max(NS[c][nd_]["norule_dP_median"] for c in NS), 1))))


C_(("h2", "C4.5 Deployment rules under imperfect verification"))
sv = ["0.05", "0.10", "0.15", "0.20", "0.30"]
C_(("p", "The rules assume that the allowable torque of a verified stem is known within 5%%. %s repeats the evaluation with verification errors of 5 to 30%%. Impairment under the strict "
        "rule rose from %s to %s of all demands as the error grew to 30%%, and under the derated rule from %s to %s; acceptable interventions changed little. The rules remain useful "
        "with imperfect verification, but their protection degrades with it, and the verification error is itself a quantity that a deployment plan would have to establish."
        % ("Table S104", p1(RV["0.05"]["strict"]["impaired"], 3), p1(RV["0.30"]["strict"]["impaired"], 2), p1(RV["0.05"]["derated"]["impaired"], 3), p1(RV["0.30"]["derated"]["impaired"], 2))))
C_(("table", "%s. Deployment rules under imperfect stem verification (relative error of the verified allowable torque; shares of all isolation demands, scenario mix, %s draws per scenario)."
            % ("Table S104", n(P["meta"]["n"] // 2)),
   ["Verification error", "Strict: acceptable", "Strict: impaired", "Derated: acceptable", "Derated: impaired", "Always: impaired"],
   [[pc(float(k), 0), p1(RV[k]["strict"]["acceptable"], 1), p1(RV[k]["strict"]["impaired"], 3), p1(RV[k]["derated"]["acceptable"], 1), p1(RV[k]["derated"]["impaired"], 3),
     p1(RV[k]["always"]["impaired"], 1)] for k in sv], [1.3, 1.2, 1.2, 1.2, 1.2, 1.2], 16))
C_(("h2", "C4.6 Trade-off between intervention coverage and barrier protection"))
C_(("p", "The two rules are screening policies for this intervention, not risk-optimal procedures. The derated rule served %s of demands and ended acceptably in %s of all demands, about "
        "%s more acceptable interventions than the strict rule in relative terms, at a modeled impairment of %s of all demands; the strict rule served %s with no observed impairment. "
        "Which is preferable depends on what the analysis does not model: the consequence of failing to isolate the inventory, the availability and effectiveness of the alternatives of "
        "%s, and the time each takes. A facility that has a dedicated fire-truck supply or remotely operated isolation for its critical valves can afford the strict rule; one that does "
        "not may prefer the derated rule's coverage. Neither rule is claimed to minimize overall plant risk."
        % (p1(ag["derated"]["served"], 1), p1(ag["derated"]["acceptable"], 1), pc(ag["derated"]["acceptable"] / ag["strict"]["acceptable"] - 1, 0), p1(ag["derated"]["impaired"], 2),
           p1(ag["strict"]["served"], 1), "Table S101")))

C_(("h2", "C4.7 Discussion, validation planning and limitations"))
C_(("p", "The study supports three general observations about interventions that depend on another protective system. First, an intervention can be assessed only jointly with the barriers it "
        "draws on and acts on: the acceptable-intervention probability of the baseline and the constrained tool was similar, and the difference that matters, how often each impaired a barrier, "
        "appeared only in the joint metric. Second, the protective system's state matters more than the intervention's demand: a well-sized firewater ring absorbed the tool easily even during a "
        "major fire, whereas a degraded one was already unable to meet its protected demand, and the tool then drew a few psi more from a failing barrier; verifying pump status and concurrent "
        "demand is therefore more important than minimizing the tool's flow. Third, knowledge of equipment "
        "condition is a safety function in its own right: an unverified stem turned a constraint met on paper into an over-torque probability several times larger, and parameter uncertainty about "
        "real facilities was larger than any Monte Carlo interval. These observations are consistent with the view that quantitative risk assessment informs decisions through its structure and its "
        "sensitivities more than through point estimates [@Apostolakis2004; @Aven2016]."))
C_(("p", "A fourth observation concerns information. Without independent verification, about one demand in %s ended with the operator believing that the inventory was isolated when "
        "it was not, a failure mode that no mechanical or hydraulic improvement removes. Verification removed most of it, but its value was bounded by time: the analytical boundary of Eq. (C2) "
        "gives the structure of the trade-off, and the full model shows that in short windows the bound is reached by the time an ordinary check takes. Verification should therefore be "
        "designed for speed as much as for accuracy, and a deployment plan should state the time it allows for verification against the time to escalation of the scenarios it covers."
        % n(1 / AR["V0"]["FI"])))
C_(("p", "Any future validation must account for the clustering of trials. Repeated trials on the same valve are not independent trials across valves; with m trials per valve and an "
        "intraclass correlation ρ the effective number of trials is N/(1 + (m − 1)ρ) [@Kish1965]. Demonstrating a false-isolation probability below 1%% at 95%% confidence with zero failures "
        "needs %s independent trials (exact binomial [@Clopper1934]); with 20 trials per valve and an assumed ρ = 0.1 it needs about %s trials, that is %s valves or %s trials in complete sets of 20 (%s). Acceptance criteria and tolerances should be fixed "
        "before such a program starts."
        % (n([r for r in PIL if r["target"] == 0.01 and r["m"] == 1][0]["n_independent"]), n([r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]["n_trials"]),
           n([r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]["n_valves"]),
           n([r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]["n_valves"] * 20), "Table S105")))
C_(("table", "%s. Zero-failure demonstration of a false-isolation probability below a target at 95%% confidence: trials needed with independent trials and with m trials per valve and intraclass "
            "correlation ρ (design effect 1 + (m − 1)ρ); valves = trials/m rounded up; approximate planning values under the assumed ρ." % "Table S105",
   ["Target", "Independent trials", "m = 5, ρ = 0.1", "m = 20, ρ = 0.1", "m = 20, ρ = 0.3"],
   [[pc(tg, 1), n([r for r in PIL if r["target"] == tg and r["m"] == 1][0]["n_independent"])] +
    ["%s (%s valves)" % (n(x["n_trials"]), n(x["n_valves"])) for x in [[r for r in PIL if r["target"] == tg and r["m"] == m and r["rho"] == rr][0] for m, rr in ((5, 0.1), (20, 0.1), (20, 0.3))]]
    for tg in (0.01, 0.005, 0.001)], [0.9, 1.2, 1.4, 1.4, 1.4], 16))
C_(("p", "The limitations are substantial. All valve, stem, supply and network inputs are assumed distributions; the network is a single representative ring, not a model of a particular "
        "facility; the surge model is a conservative screening model verified against a transient solution but not against measurements; the relief valve is modeled with a set-point scatter and "
        "an override, without its dynamics [@Bukowski2009; @Majdic2021]; human error is represented only by two setting errors with assumed probabilities; and the device has not been built. The "
        "illustrative 1%% over-torque constraint is not an accepted industrial criterion. The decision rule was evaluated on independent random numbers but within the same model, which is a check of "
        "consistency, not a validation. The verification, timing and consequence layer adds assumed probabilities, times and dimensionless losses for which no field data were available, "
        "and its conclusions are conditional on them. %s lists predictions that experiments could falsify; quantitative tolerances for each should be set before testing." % "Table S106"))
C_(("table", "%s. Testable predictions and future validation." % "Table S106",
   ["Prediction of the model", "Validation method", "Falsified if"],
   [["Surge on stall dominates stem over-torque; an accumulator absorbing 75% of it cuts over-torque by more than half", "Instrumented hydraulic test rig with a stall load", "Measured peak torque with an accumulator is not markedly lower"],
    ["Peak torque at stall follows the relief setting with a bounded override", "Rig with calibrated relief valves", "Override exceeds the modeled range"],
    ["A degraded stem reduces the acceptable isolation capability at a fixed safety constraint", "Controlled valve-load tests on corroded or derated stems", "Capability is maintained without loss of margin"],
    ["Concurrent fire demand in a healthy ring leaves the tool's operation and the reserve unaffected", "Hydraulic network test or calibrated plant model", "Reserve or tap pressure falls appreciably"],
    ["In a degraded network the tool's withdrawal adds only a few psi of pressure loss at the protected nodes, but draws on a reserve that is already exhausted", "Network test with a pump out of service", "Incremental loss much larger, or reserve available"],
    ["Verified valve information reduces over-torque decisively", "Blinded comparison with known valve characteristics", "No reduction"],
    ["Operator judgment confirms isolation falsely in a few percent of interventions; position and identity verification reduces this several-fold", "Drills with blinded partial strokes, slip and wrong-valve set-ups", "False confirmations similar with and without verification"],
    ["Verification stops paying off at a delay well below the analytical bound when the window is short", "Timed drills against scenario windows", "Benefit persists up to the analytical bound"]],
   [3.2, 2.2, 2.3], 15))

# ===================================================================================================== supplementary information
def _relabel(x):
    if isinstance(x, str):
        x = re.sub(r"\bSections (\d)", r"Sections A\1", x)
        x = re.sub(r"\bSection (\d)", r"Section A\1", x)
        x = re.sub(r"\b(Figs?\.) (\d+)", r"\1 A\2", x)
        x = re.sub(r"\b(Tables?) (\d+)", r"\1 A\2", x)
        x = re.sub(r"(A\d+(?:\.\d+)?(?:, | and | to |–))(\d+)\b", r"\1A\2", x)
        return x
    if isinstance(x, (list, tuple)):
        return type(x)(_relabel(i) for i in x)
    return x


def build_si(jbs_blocks, jbs_si):
    """Part A: the technical model and design study (sections 2 to 6 and the mechanical feasibility section of the computational study),
    relabelled A2... ; Part B: the process-safety study details."""
    S_(("title", "Supplementary Information"))
    S_(("small", TITLE_PSP))
    S_(("small", "Leon Sandler, Independent Researcher, Northbrook, Illinois, USA"))
    S_(("blank",))
    S_(("h1", "Part A. Tool model, verification and design study"))
    S_(("p", "Part A documents the Monte Carlo model of the firewater-powered valve operator on which the main text relies: architecture and operating rule, equations, input distributions, "
             "verification (including a method-of-characteristics check of the surge model), the design study that selected the safety-constrained configuration, robustness, sensitivity and "
             "preliminary mechanical loads (Sections A2 to A7), followed by further details (Sections A8 to A15). These results use the tool model's own supply representation (a mix of "
             "firewater ring, fire truck and municipal hydrant sources); the network scenarios of the main text are documented in Part B (Sections B1 to B6). Figures and tables are numbered "
             "S1, S2, ... in order of appearance throughout this document: Part A contains <<PF:A>> and <<PT:A>>, Part B <<PT:B>>, Part C <<PT:C>>."))
    keep = False
    for b in jbs_blocks:
        if b[0] == "h1":
            hd = b[1]
            keep = hd[:2] in ("2.", "3.", "4.", "5.", "6.")
            if keep:
                b = ("h1", "A" + hd)
        elif b[0] == "h2":
            hd = b[1]
            if hd.startswith("7.4"):
                keep = True
            if keep:
                b = ("h2", "A" + hd)
        if b[0] in ("h1",) and b[1].startswith("8."):
            keep = False
        if keep:
            PS.append(_relabel(b) if b[0] not in ("fig",) else (b[0], b[1], _relabel(b[2])) + tuple(b[3:]))
    # the kept subsection 7.4 of the computational study becomes its own section A7 (there is no A7.1 to A7.3 here)
    for i, b in enumerate(PS):
        if b[0] == "h2" and b[1].startswith("A7.4 "):
            PS[i] = ("h1", "A7. " + b[1][5:])
        elif b[0] in ("p", "p0"):
            PS[i] = (b[0], b[1].replace("Section A7.4", "Section A7")) + tuple(b[2:])
    # Fig. A2 (verification) is first cited in Section A4.2 but was placed in A6.1: move it after the paragraph that first cites it, so that captions follow citation order
    i_fig = next(i for i, b in enumerate(PS) if b[0] == "fig" and b[2].startswith("Fig. A2."))
    i_ref = next(i for i, b in enumerate(PS) if b[0] in ("p", "p0") and "Fig. A2" in b[1])
    if i_ref < i_fig:
        PS.insert(i_ref + 1, PS.pop(i_fig))
    for b in jbs_si:
        if b[0] in ("title", "author", "small", "blank"):
            continue
        if b[0] == "h1" and re.match(r"S\d+\. ", b[1]):            # supplementary sections of Part A continue the A numbering (A8 ...)
            k, rest = b[1].split(". ", 1)
            b = ("h1", "A%d. %s" % (7 + int(k[1:]), rest))
        PS.append(_relabel(b) if b[0] != "fig" else (b[0], b[1], _relabel(b[2])) + tuple(b[3:]))
    # ---------------- Part B
    S_(("h1", "Part B. Process-safety study"))
    S_(("h2", "B1 Firewater network"))
    S_(("p", "Ring main of 2,000 m perimeter with 12 junctions and 10 in (0.254 m) pipes; Hazen-Williams coefficient C uniform on [80, 130] per realization; two pump stations at junctions 0 and 6 "
             "drawing from a tank at zero suction head, each with the curve H = H0 (1 - r (Q/Qr)^2), rated 1,500 gpm at 125 psi, shut-off head 1.2 times the rated head; tool connection through a "
             "50 m, 6 in lateral (C = 110) at a random junction. Global gradient algorithm with damping in the first five iterations, convergence when the largest flow change is below 1e-7 m3/s. "
             "Protected demand: max(current fire demand, 2,500 gpm) at the current fire junctions (at standby: two random junctions), required pressure 100 psi. Spare flow: largest added tool "
             "withdrawal (bisection, 30 steps, cap 4,000 gpm) for which every protected junction keeps 100 psi. Flow at 20 psi residual: bisection on the tap pressure. Scenario D and E pumps: "
             "capacity factor uniform on [0.6, 0.85] applied to the rated flow and head, and one pump out of service with probability 0.5. The operator's assumed spare flow in scenario E is that "
             "of the same ring with both pumps rated and no fire demand."))
    rows = [[s, n(NET[s]["Ps"]["p50"]), n(NET[s]["Qa"]["p50"]), "%s (%s to %s)" % (n(NET[s]["Qspare"]["p50"]), n(NET[s]["Qspare"]["p5"]), n(NET[s]["Qspare"]["p95"])),
             n(NET[s]["fire_total"]["p50"])] for s in SCN]
    S_(("table", "Table S12. Network quantities by scenario (%s realizations each): static pressure at the tool connection with the current fire demand flowing (psi), flow at a 20 psi residual "
                 "(gpm), spare flow (gpm, median and 5th to 95th percentile) and concurrent fire demand (gpm)." % n(P["meta"]["n_net"]),
         ["Scenario", "Ps", "Q at 20 psi", "Spare flow", "Fire demand"], rows, [2.6, 0.8, 1.0, 1.6, 1.0], 15))
    S_(("p", "Benchmark of the flow-test curve against the network (%s cases): median largest relative deviation %s at standby and %s with moderate fire demand; largest over all cases %s."
             % (n(BEN["n"]), pc(BEN["by_case"]["standby"], 1), pc(BEN["by_case"]["moderate demand"], 1), pc(BEN["max_rel_error_max"], 1))))
    S_(("h2", "B2 Joint outcomes, all configurations"))
    rows = []
    for s in list(SC):
        for k in NAMES:
            j = SC[s][k]
            cc = j.get("cluster_ci")
            rng_ = lambda key: ("%s–%s" % (p1(cc[key][0], 1), p1(cc[key][1], 1))) if cc else "–"
            rows.append([s, k.split(" (")[0], p1(j["S"]["p"], 1), p1(j["T"]["p"], 2), p1(j["F"]["p"], 2), p1(j["D"]["p"], 2), p1(j["acceptable"]["p"], 1), rng_("acceptable"),
                         p1(j["acceptable_if_independent"], 1), p1(j["impairment"]["p"], 2), rng_("impairment"), p1(j["impairment_if_independent"], 2)])
    S_(("table", "Table S13. Joint outcomes for the three configurations in every scenario and with the simplified supply model of Part A: S, T, F, D, acceptable intervention (joint, 95%% "
                 "interval from a bootstrap over the network realizations, and the product of the marginals), impairment (same). The network scenarios pair %s valve draws with %s network "
                 "realizations; the bootstrap resamples realizations (400 resamples)." % (n(P["meta"]["n"]), n(P["meta"]["n_net"])),
         ["Scenario", "Configuration", "S", "T", "F", "D", "Acc.", "Acc. 95% (clusters)", "Acc. (product)", "Imp.", "Imp. 95% (clusters)", "Imp. (product)"], rows,
         [1.8, 1.4, 0.6, 0.6, 0.6, 0.6, 0.6, 0.95, 0.7, 0.6, 0.95, 0.7], 12))
    rows = []
    for s in SCN:
        for k in (BASE_K, NORULE_K, REC_K):
            j = SC[s][k]
            rows.append([s, k.split(" (")[0], p1(j["pre_existing_deficiency"], 1), p1(j["F"]["p"], 2), p1(j["F_with_pre_existing"], 2), p1(j["F_without_pre_existing"], 2),
                         p1(j["induced_deficiency"], 2), n(j["dP_median_psi"], 2), n(j["dP_p95_psi"], 2)])
    S_(("table", "Table S13b. Separation of firewater outcomes: share of interventions in a network already unable to deliver the protected demand at the required pressure "
                 "(pre-existing deficiency); reserve violation F in total, in a deficient and in an adequate network; deficiency induced by the tool (adequate without the tool, "
                 "deficient with it); and the incremental pressure loss at the protected junctions caused by the tool's flow, median and 95th percentile over interventions with flow (psi).",
         ["Scenario", "Configuration", "Pre-existing", "F", "F, deficient", "F, adequate", "Induced", "ΔP median", "ΔP p95"], rows, [1.9, 1.5, 0.9, 0.7, 0.8, 0.8, 0.8, 0.8, 0.8], 12))
    S_(("h2", "B3 Valve condition, setting errors and derating"))
    rows = [[k, p1(v["S"]["p"], 1), p1(v["T"]["p"], 2), p1(v["acceptable"]["p"], 1)] for k, v in COND["setting errors"].items()]
    S_(("table", "Table S14. Relief-setting errors with probability p (safety-constrained configuration, scenario A).", ["Error", "S", "T", "Acceptable"], rows, [2.6, 1, 1, 1], 15))
    rows = [[n(r["factor"], 1), p1(r["unchanged_setting"]["T"], 1), p1(r["unchanged_setting"]["acceptable"], 1), n(r["recalibrated"]["mult"], 3) if r["recalibrated"] else "none",
             p1(r["recalibrated"]["T"], 2) if r["recalibrated"] else "–", p1(r["recalibrated"]["acceptable"], 1) if r["recalibrated"] else "–"] for r in DER]
    S_(("table", "Table S15. Stem strength relative to the data sheet: over-torque and acceptable intervention with the data-sheet setting, and with the relief recalibrated so that the upper 95% "
                 "limit of over-torque is at most 1% (multiplier of the actual allowable torque).",
         ["Factor", "T, data sheet", "Acceptable, data sheet", "Recalibrated multiplier", "T, recalibrated", "Acceptable, recalibrated"], rows, [0.8, 1, 1.2, 1.2, 1, 1.2], 15))
    S_(("h2", "B4 Outer loop over the input assumptions"))
    S_(("p", "Each of %s assumption sets draws: breakaway-torque multiplier log-uniform on [1/1.5, 1.5]; added torque scatter uniform on [0, 0.15]; stem-strength multiplier uniform on [0.85, 1.15]; "
             "surge multiplier log-uniform on [0.5, 2]; seizure-probability multiplier log-uniform on [0.5, 2]; efficiency shift uniform on [-0.04, 0.04]. Inner loop: %s draws in scenario B. "
             "Partial rank correlations with the over-torque probability: %s." % (n(OUT["n_outer"]), n(OUT["n_inner"]), "; ".join("%s %s" % (lab[k], n(v, 2)) for k, v in OUT["prcc_T"].items()))))
    S_(("h2", "B5 Deployment rules by scenario"))
    rows = []
    for s, v in RULE["per_scenario"].items():
        for k in ("always", "strict", "derated"):
            x = v[k]
            rows.append([s, k, p1(x["served"], 1), p1(x["acceptable"], 1), p1(x["impaired"], 3), p1(x["acceptable_given_deployed"], 1) if x["acceptable_given_deployed"] is not None else "–",
                         p1(x["impaired_given_deployed"], 3) if x["impaired_given_deployed"] is not None else "–", "%s / %s" % (n(x["n_deployed"]), n(x["n_clusters_deployed"])),
                         p1(x["ub_draws"], 3) if x["ub_draws"] is not None else "–", p1(x["ub_clusters"], 2) if x["ub_clusters"] is not None else "–"])
    S_(("table", "Table S16. Deployment rules by scenario: shares of demands, conditional rates, number of deployed draws / distinct network realizations among them, and one-sided 95% "
                 "Clopper-Pearson upper bounds of P(impairment | deployed) treating draws as independent, and treating each network realization as one observation (conservative).",
         ["Scenario", "Rule", "Served", "Acceptable", "Impaired", "Acc. | dep.", "Imp. | dep.", "Deployed / realizations", "Bound (draws)", "Bound (realizations)"], rows,
         [1.8, 0.7, 0.7, 0.8, 0.7, 0.8, 0.8, 1.2, 0.8, 0.9], 12))
    S_(("h2", "B6 Sensitivity to the firewater network"))
    rows = []
    for case, v in NS.items():
        for scn_ in ("B moderate firefighting", "D degraded pumping"):
            x = v[scn_]
            rows.append([case, scn_.split(" ")[0], n(x["spare_p50"]), p1(x["pre_existing"], 0), p1(x["rule_acceptable"], 1), p1(x["rule_impairment"], 2), p1(x["norule_F"], 1),
                         p1(x["norule_F_without_pre_existing"], 2), n(x["norule_dP_median"], 2)])
    S_(("table", "Table S17. One-at-a-time sensitivity of the network results (illustrative research cases; %s realizations and %s valve draws per case; scenarios B and D): median spare flow "
                 "(gpm), share of realizations deficient without the tool, acceptable intervention and impairment of the safety-constrained tool with the reserve rule, and without the rule: "
                 "reserve violation in total and in an adequate network, and the median incremental pressure loss (psi)." % (n(120), n(P["meta"]["n"] // 4)),
         ["Case", "Scen.", "Spare flow", "Deficient", "Acc. (rule)", "Imp. (rule)", "F (no rule)", "F adequate (no rule)", "ΔP (no rule)"], rows,
         [2.6, 0.5, 0.8, 0.8, 0.8, 0.8, 0.8, 1.0, 0.8], 12))
    # v3.3.3: order Part B by first citation in the main text (separation table before the joint-outcome table; network sensitivity before the rules
    # by scenario); Part B tables are not cited inside the SI, so they can be reordered freely
    pb0 = next(i for i, b in enumerate(PS) if b[0] == "h1" and b[1].startswith("Part B"))

    def _idx(pred):
        return next(i for i, b in enumerate(PS) if i > pb0 and pred(b))
    i13 = _idx(lambda b: b[0] == "table" and b[1].startswith("Table S13. "))
    i13b = _idx(lambda b: b[0] == "table" and b[1].startswith("Table S13b. "))
    PS[i13], PS[i13b] = PS[i13b], PS[i13]
    i5 = _idx(lambda b: b[0] == "h2" and b[1].startswith("B5 "))
    i6 = _idx(lambda b: b[0] == "h2" and b[1].startswith("B6 "))
    sec5, sec6 = PS[i5:i6], PS[i6:]
    sec6[0] = ("h2", "B5 " + sec6[0][1][3:])
    sec5[0] = ("h2", "B6 " + sec5[0][1][3:])
    PS[i5:] = sec6 + sec5
    # ---------------- Part C (v3.3): full methodology and results moved from the main text to meet the 7,000-word limit
    S_(("h1", "Part C. Extended methodology and results"))
    S_(("p", "Part C gives the full methodology and the additional results that the main text summarizes to meet the journal's length limit. Its equations are numbered C1 to C3 "
             "(Eq. (C2) is Eq. (3) of the main text); figures and tables cited without the prefix S are those of the main text."))
    PS.extend(PCB)


# ===================================================================================================== supplementary numbering (v3.2.2)
_LEG = re.compile(r"\b(Figs?\.|Figures?|Tables?)(\s+)([AS]\d+[a-z]?(?:(?:, | and | to |–)[AS]\d+[a-z]?)*)")
_PH = re.compile(r"<<(FR|TR|F|T):([AB]):([AS]\d+b?)(?:-([AS]\d+b?))?>>")


def _walk(x, fn):
    if isinstance(x, str):
        return fn(x)
    if isinstance(x, (list, tuple)):
        return type(x)(_walk(i, fn) for i in x)
    return x


def renumber_si():
    """Number all supplementary figures and tables S1, S2, ... in order of appearance (Part A, its further details, Part B); rewrite the legacy
    A-/S-labels inside the SI (the same S12 to S16 labels occur in Part A and in Part B, so a label is resolved within its own part first) and the
    <<F:part:label>>, <<T:...>>, <<FR:part:a-b>>, <<TR:...>> placeholders of the main text and the SI.  Returns (figure map, table map)."""
    b_start = next(i for i, b in enumerate(PS) if b[0] == "h1" and b[1].startswith("Part B"))

    def key_of(b, g):
        if b[0] == "table":
            m = re.match(r"Table ([AS]\d+b?)\. ", b[1])
            return ("T", g, m.group(1)) if m else None
        if b[0] == "fig":
            m = re.match(r"Fig\. ([AS]\d+)\. ", b[2])
            return ("F", g, m.group(1)) if m else None
        return None

    # v3.3.2: place every supplementary figure and table right after the paragraph that first cites it, so that numbering, placement and first
    # citation all follow the same sequence (the journal asks for supplementary tables and figures "in sequential order")
    keys = {}
    for i, b in enumerate(PS):
        k = key_of(b, "B" if i >= b_start else "A")
        if k:
            keys[k] = i
    first = {}
    for i, b in enumerate(PS):
        if b[0] not in ("p", "p0"):
            continue
        g = "B" if i >= b_start else "A"
        for m in _LEG.finditer(b[1]):
            kind = "T" if m.group(1).startswith("Table") else "F"
            for t in re.findall(r"[AS]\d+[a-z]?", m.group(3)):
                lab = t if kind == "T" else re.match(r"[AS]\d+", t).group(0)
                k = (kind, g, lab) if (kind, g, lab) in keys else (kind, "B" if g == "A" else "A", lab)
                if k in keys and k not in first:
                    first[k] = (i, m.start())
    moved = {keys[k] for k in first}
    after = {}
    for k, (i, pos) in first.items():
        after.setdefault(i, []).append((pos, keys[k]))
    old = list(PS)
    PS.clear()
    for i, b in enumerate(old):
        if i in moved:
            continue
        PS.append(b)
        for _, j in sorted(after.get(i, [])):
            PS.append(old[j])
    b_start = next(i for i, b in enumerate(PS) if b[0] == "h1" and b[1].startswith("Part B"))
    c_start = next((i for i, b in enumerate(PS) if b[0] == "h1" and b[1].startswith("Part C")), len(PS))
    fig, tab = {}, {}
    part_nums = {}
    for i, b in enumerate(PS):
        g = "B" if i >= b_start else "A"
        part = "A" if i < b_start else ("B" if i < c_start else "C")
        if b[0] == "table":
            m = re.match(r"Table ([AS]\d+b?)\. ", b[1])
            assert m and (g, m.group(1)) not in tab, b[1][:60]
            tab[(g, m.group(1))] = len(tab) + 1
            part_nums.setdefault(("T", part), []).append(len(tab))
        elif b[0] == "fig":
            m = re.match(r"Fig\. ([AS]\d+)\. ", b[2])
            assert m and (g, m.group(1)) not in fig, b[2][:60]
            fig[(g, m.group(1))] = len(fig) + 1
            part_nums.setdefault(("F", part), []).append(len(fig))

    def res(kind, g, lab):
        d = fig if kind == "F" else tab
        if (g, lab) in d:
            return d[(g, lab)]
        return d[("B" if g == "A" else "A", lab)]

    def legacy(g):
        def rep(m):
            kind = "T" if m.group(1).startswith("Table") else "F"
            plural = m.group(1) in ("Figs.", "Figures", "Tables")

            def tok(mm):
                lab = mm.group(0)
                if kind == "T":
                    return "S%d" % res("T", g, lab)
                m2 = re.match(r"([AS]\d+)([a-z]?)", lab)
                return "S%d%s" % (res("F", g, m2.group(1)), m2.group(2))
            word = ("Tables" if plural else "Table") if kind == "T" else ("Figures" if plural else "Figure")
            return word + m.group(2) + re.sub(r"[AS]\d+[a-z]?", tok, m.group(3))
        return lambda s: _LEG.sub(rep, s)

    def part_rng(kind, part):
        xs = part_nums[(kind, part)]
        assert xs == list(range(xs[0], xs[-1] + 1)), (kind, part)
        w = ("Figures" if kind == "F" else "Tables") if len(xs) > 1 else ("Figure" if kind == "F" else "Table")
        return "%s S%d–S%d" % (w, xs[0], xs[-1]) if len(xs) > 1 else "%s S%d" % (w, xs[0])

    def ph(s):
        s = re.sub(r"<<P([FT]):([ABC])>>", lambda m: part_rng(m.group(1), m.group(2)), s)

        def rep(m):
            kind, g, a, b = m.groups()
            if kind in ("F", "T"):
                return ("Figure S%d" if kind == "F" else "Table S%d") % res(kind, g, a)
            k = kind[0]
            lo, hi = sorted((res(k, g, a), res(k, g, b)))
            w = "Figures" if k == "F" else "Tables"
            return ("%s S%d–S%d" if hi == lo + 1 else "%s S%d and S%d") % (w, lo, hi)   # only two-item ranges remain in use
        return _PH.sub(rep, s)

    for i, b in enumerate(PS):
        PS[i] = _walk(_walk(b, legacy("B" if i >= b_start else "A")), ph)
    for i, b in enumerate(PB):          # main text: always "Supplementary Figure/Table Sx"
        PB[i] = _walk(b, lambda s: re.sub(r"\b(Figures?|Tables?) S(\d)", r"Supplementary \1 S\2", ph(s.replace("Supplementary <<", "<<"))).replace("Supplementary Supplementary", "Supplementary"))
    for blocks in (PS, PB):
        for b in blocks:
            _walk(b, lambda s: (_ for _ in ()).throw(AssertionError("unresolved: " + s[:80])) if "<<" in s else s)
    return fig, tab
