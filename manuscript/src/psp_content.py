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
          "model in five emergency scenarios. A safety-constrained configuration reduced stem over-torque from %s to %s. Healthy networks absorbed the tool's withdrawal; degraded ones "
          "were usually deficient before the tool was connected. Operator judgement falsely confirmed isolation in %s of demands, and independent position and identity verification "
          "reduced this to %s. A derived boundary for the verification delay that offsets its benefit matched simplified simulations within %s min, but in the full model the tolerable "
          "delay shrank to %s min for a 30-minute escalation window and vanished for a 15-minute window. A conditional deployment rule produced no observed barrier impairment under the "
          "sampled conditions, at reduced isolation coverage. Results are concept-stage simulations under assumed inputs."
          % (p1(scA[BASE_K]["T"]["p"], 0), p1(scA[REC_K]["T"]["p"], 1), p1(AR["V0"]["FI"], 1), p1(AR["V3"]["FI"], 1), n(sim_err, 1), n(cx30["d_cross"], 1))))
A(("h1", "Keywords"))
A(("p0", "Loss prevention; Safety barriers; Value of information; Hydraulic transients; Protective systems"))

# ===================================================================================================== 1 introduction
A(("h1", "1. Introduction"))
A(("p", "Isolating an inventory quickly is one of the most effective ways to stop a release from escalating. Investigations by the U.S. Chemical Safety Board of refinery fires have repeatedly "
        "examined whether releases could be isolated promptly once they had started [@Holmstrom2010; @Grim2015]. Remotely operated emergency isolation valves address part of this problem, but many "
        "process valves are operated manually or by actuators that depend on electrical power or instrument air, and a loss of these utilities can coincide with the event in which isolation is needed. "
        "Large or seized manual valves may then require torque that operators cannot apply safely, or that portable electric and pneumatic operators cannot deliver without the utilities they depend on "
        "[@Olsen2024; @YPF2026]."))
A(("p", "Almost every hazardous facility owns a pressurized, regularly inspected source of hydraulic power: its firewater system [@Nolan2017; @API2001; @NFPA20; @NFPA25]. A water-hydraulic "
        "motor driven through a fire hose can multiply torque without electricity or compressed air [@Majdic2019; @Yang2015], which makes firewater an attractive energy source for emergency valve "
        "actuation. The same property creates the central safety question of this paper. The firewater system is itself a protective layer [@CCPS_LOPA; @Dowell1998], and the events that require "
        "emergency isolation are often the events that require firefighting water. An intervention that restores one barrier, isolation, draws on another, fire protection. It can also damage the "
        "equipment it acts on: a torque high enough to free a seized valve can exceed the allowable torque of its stem, and the stall at the end of travel produces a pressure surge in the supply hose "
        "[@Ghidaoui2005; @Drago2017]."))
A(("p", "Safety barriers are commonly analyzed one at a time, or as independent layers whose failure probabilities are multiplied [@Sklet2006; @CCPS_LOPA]. Dependencies between barriers, shared "
        "resources and common causes, are known to invalidate that independence [@Hollnagel2008; @Khakzad2013; @Landucci2015]; barrier diagrams are useful only when such dependencies are "
        "represented explicitly [@Pitblado2014; @Brito2026], and crediting a device as a protection layer requires evidence of its reliability [@CCPS_LOPA; @Olsen2020]. The concept of barrier dependency is therefore not new. What is missing for interventions of the kind considered here is a quantitative "
        "treatment that evaluates the restored barrier, the equipment it acts on and the protective system it draws from on the same simulated events, and that turns the result into conditions for "
        "deployment."))
A(("p", "A mechanically completed stroke is also not an isolated inventory. The operator must know that the intended valve was operated, that it reached its closed position and that it "
        "seals, and must achieve this before the event escalates [@Ahmad2016; @Swain1983; @Kirwan1994]. A motor that has turned the expected number of revolutions can have slipped on its coupling, "
        "the valve can have stalled short of its seat, a valve at its closed position can leak, and under stress the wrong valve can be operated. Independent verification reduces these "
        "uncertainties but takes time, which is the classical trade-off of the value of information [@Howard1966]; in an emergency the time spent verifying is time in which the event develops."))
A(("p", "This paper develops a coupled probabilistic framework for emergency valve isolation in which mechanical actuation, firefighting-resource availability, independent valve-state "
        "verification and time-dependent human response are treated as interacting safety constraints. The framework distinguishes mechanical stroke completion from verified and timely "
        "process isolation, evaluates the consequences of both intervention and non-intervention in an event tree [@CCPS_CPQRA; @Andrews2000], and couples the failure mechanisms through a "
        "shared emergency-severity variable [@Mosleh1998]. An analytical boundary for the verification delay beyond which additional information no longer improves timely isolation is derived "
        "and tested by simulation, and risk-benefit maps identify the conditions under which the intervention is beneficial, conditional or counterproductive. Applied to firewater-powered "
        "emergency valve actuation, the framework yields a conditional deployment rule that states which equipment information, hydraulic verification and time margin are required before "
        "deployment. It is intended for concept-stage safety assessment, not field certification: the input distributions are assumptions, the device has not been built, and the results are "
        "framed as testable predictions (Section 8)."))

# ===================================================================================================== 2 context
A(("h1", "2. Industrial emergency-response context"))
A(("p", "The intervention considered is the manual or semi-manual closing of a process valve during a loss of utilities, typically a gate, plug or butterfly valve of 12 to 36 inches whose breakaway "
        "torque may be raised by corrosion, packing friction or long inactivity [@Drago2017]. %s compares the means available. None is universally preferable: each depends on a resource that may be "
        "unavailable in the same event, and the comparison is about dependencies, not performance. A non-electrical tool is not automatically suitable for explosive atmospheres; mechanical ignition "
        "sources must be assessed against the applicable requirements [@ISO80079]." % t("alt")))
A(("table", "%s. Means of operating a stiff or seized valve during a loss of utilities, by their dependencies (qualitative, author's assessment)." % t("alt"),
   ["Means", "Depends on", "Principal safety consideration", "Preferable when"],
   [["Manual (handwheel, extension, cheater bar)", "Operator effort and access", "Limited torque; operator exposure near the release; uncontrolled force", "Small valves, low breakaway torque, safe access"],
    ["Portable battery-electric operator", "Charged batteries", "Charging logistics; hazardous-area certification", "Moderate torque, short strokes"],
    ["Portable pneumatic operator", "Compressed air or bottled gas", "Air supply may be lost with the same event", "Plant air independent of the event"],
    ["Portable hydraulic power unit", "Engine or electric pack", "Deployment time, equipment mass, leakage", "Planned work, high torque"],
    ["Firewater-powered operator (this study)", "Firewater pressure and spare flow", "Competition with firefighting; stem over-torque; surge on stall", "Healthy firewater system with verified reserve"],
    ["Dedicated fire-truck supply", "Pumper availability", "Truck taken from firefighting duty", "Truck available and not needed for fire attack"]],
   [2.3, 1.7, 2.6, 2.1], 16))
A(("p", "The firewater-powered operator considered here (%s) connects to a hydrant or monitor outlet, passes the water through a coupling with a strainer, a flow limiter, a slow-opening shut-off and an "
        "inlet relief valve that limits the torque, and drives a water-hydraulic motor and planetary gearbox whose reaction is taken by an arm clamped to the valve. Two configurations are evaluated "
        "throughout. The baseline (200 cc/rev motor, 250:1 reduction, 60 gpm flow limit, relief set at twice the median breakaway torque of the valve class) is the concept as first proposed. "
        "The safety-constrained configuration was selected in a separate design study, summarized in the Supplementary Information (Section A6.6, <<T:A:A5>> and <<F:A:A9>>), as the design with the most safe strokes whose "
        "over-torque probability stayed below an illustrative 1%% with 95%% confidence: %s cc/rev, %s:1, a %s gpm flow limit, a relief set at %s times the nominal allowable stem torque, a hose-side "
        "accumulator that absorbs three quarters of the stall surge, and slow creep flows of %s and %s gpm during the first and last turns of the stroke. It also limits its flow to the spare flow of "
        "the source when that is known (the reserve rule)."
        % (f("arch"), n(D["D"]), n(D["R"]), n(D["q"]), n(D["mult"], 2), n(D["cs"]), n(D["ce"]))))
A(("fig", "Fig1_architecture.png", "%s. Architecture of the firewater-powered valve operator. Water from a shared or dedicated source reaches the coupling (strainer and flow limiter, slow-opening "
        "shut-off, inlet relief valve that limits the torque, optional accumulator), drives the motor and gearbox, and is discharged through a hose. The torque reaches the valve stem through an "
        "interface and a reaction arm." % f("arch"), 6.4))

# ===================================================================================================== 3 hazards and barrier dependencies
A(("h1", "3. Hazard identification and safety-barrier interactions"))
A(("p", "A preliminary hazard analysis in the format of a HAZOP study [@Dunjo2010] was developed by the author for the intervention (%s). It is a concept-stage screening, not a completed "
        "multidisciplinary plant HAZOP, and its purpose is to identify the deviations that the quantitative model must represent. Human factors appear in several rows: misreading a valve data sheet, "
        "setting the relief from the wrong chart, connecting to the wrong outlet and deciding under time pressure [@Swain1983; @Idris2020]." % t("haz")))
A(("table", "%s. Preliminary hazard analysis of firewater-powered emergency valve actuation (author-developed; deviations marked * are quantified in this study)." % t("haz"),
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
A(("p", "The quantified deviations define four events for each simulated intervention (%s): S, the stroke is completed within the time limit (the isolation barrier is restored); T, the peak torque "
        "on the stem exceeds its true allowable torque; D, the peak exceeds the damage threshold (a multiple between 1.3 and 2.0 of the allowable torque, so D implies T); and F, the tool draws more than "
        "the spare flow of a shared source, reducing the water available for firefighting. The two process-safety metrics are" % f("barriers")))
A(("eq", r"P_{\mathrm{acc}} = P\left(S \cap \bar{T} \cap \bar{F} \cap \bar{D}\right), \qquad P_{\mathrm{imp}} = P\left(T \cup F \cup D\right)", "1"))
A(("p", "the probability that the intervention restores isolation without impairing another barrier, and the probability that it impairs one. Both are evaluated on the same Monte Carlo draws, "
        "so that every dependency represented in the model, between the valve's breakaway torque and the torque applied, between firefighting demand and the pressure available to the tool, is "
        "carried into the joint events. Multiplying marginal probabilities would assume independence; Section 6.3 measures the error that this assumption would introduce. A failed stroke without T, F "
        "or D is a safe failure: isolation must then be achieved by another means, but no other barrier has been weakened."))
A(("p", "Three further events describe what the operator knows and when. I is true isolation: the stroke is completed on the correct valve (event A), the stem followed the motor and the "
        "valve seals. V+ is a positive verification indication, and W is completion, including verification and any recovery attempt, before the time at which the event would escalate. "
        "The information metrics are"))
A(("eq", r"P_{\mathrm{FI}} = P\left(\bar{I} \cap V^{+}\right), \qquad P_{\mathrm{timely}} = P\left(I \cap V^{+} \cap W\right)", "2"))
A(("p", "the probability of false isolation, the most dangerous outcome because the operator believes that the inventory has been isolated and stops looking for another means, and the "
        "probability of timely confirmed isolation."))
A(("fig", "PSP_barriers.png", "%s. Competing safety barriers in firewater-powered emergency valve actuation. The event that requires isolation is correlated with firefighting demand, and the tool shares "
        "the firewater supply. Outcome events: S (isolation restored), T and D (stem over-torque and damage) and F (firefighting reserve violated)." % f("barriers"), 6.4))

# ===================================================================================================== 4 methodology
A(("h1", "4. Probabilistic modelling methodology"))
A(("h2", "4.1 Tool and valve model"))
A(("p", "Each Monte Carlo draw samples a valve (five classes of gate, butterfly and plug valves, including a class of legacy valves with a 25%% seizure probability), its breakaway torque, its true "
        "allowable stem torque, a supply source, a hose, the efficiencies and leakage of the motor and gearbox, the scatter of the relief set-point, strainer fouling and the parameters of the surge on "
        "stall [@Ghidaoui2005; @Benfer2016; @Majdic2021]. The tool model solves the pressure balance of supply, hose, coupling and motor for the running flow, computes the stall torque limited by the "
        "relief valve, the stroke time and the water used, and computes the peak torque on the stem when the motor stalls at the end of travel or against a valve that does not break free. All inputs "
        "are assumed distributions; none is a measurement, and no published distribution of breakaway torque was found. The model is documented in Part A of the Supplementary Information: "
        "architecture (<<F:A:A1>>), equations (Section A3), input distributions (<<T:A:A1>>), verification and the effect of each mechanism (<<FR:A:A2-A3>>, <<TR:A:A2-A3>>), the "
        "torque limiter, surge, creep, design space and flow limit (<<FR:A:A4-A8>>, <<T:A:A4>>), the design study and its robustness (<<TR:A:A5-A9>>, <<FR:A:A9-A12>>), sensitivity, "
        "stroking time, water use and benchmark tools (<<FR:A:A13-A15>>), preliminary mechanical loads (<<T:A:A10>>), and further details of reproduction, model switches, water use, "
        "surge, optimization, unequal stem strength, robustness of all designs, the transient check and confidence limits (Sections A8 to A15, <<FR:A:S1-S2>>, <<TR:A:S1-S16>>). "
        "All results use %s draws per case unless stated." % n(P["meta"]["n"])))
A(("h2", "4.2 Firewater network model and emergency scenarios"))
A(("p", "In the tool model, the supply at the hydrant is represented by a flow-test curve, $P = P_s - (P_s - 20)(Q/Q_a)^{1.85}$ with static pressure $P_s$ and the flow $Q_a$ at a 20 psi residual "
        "[@NFPA291], and by an assumed distribution of spare flow. To test these simplifications and to represent firefighting demand that occurs together with the need for isolation, an independent "
        "network model was built: a 2,000 m ring main of 10 in pipe with twelve junctions and two fire pumps rated at 1,500 gpm and 125 psi (shut-off at 120%% of rated pressure) at opposite junctions "
        "[@NFPA20; @NFPA24], Hazen-Williams friction with a roughness coefficient between 80 and 130, and the tool connected through a 50 m, 6 in hydrant lateral. The network is solved by the global "
        "gradient algorithm, the method of EPANET [@Todini2013; @Rossman2000], implemented independently and checked against an analytic two-pipe solution to round-off. The firefighting reserve is the "
        "largest additional withdrawal at the tool's connection for which the network can still deliver the protected demand, the larger of the current fire demand and an assumed design fire flow of "
        "2,500 gpm, at 100 psi at the fire-demand junctions [@API2001; @Zhou2020]. The tool's flow is a small fraction of these quantities, so the reserve is threatened only when the network is "
        "already near its capacity."))
A(("p", "%s defines five scenarios. In each, every valve draw is paired with a random network realization (pipe roughness, pump condition, location of the tool and of the fires), so that the "
        "pressure and flow available to the tool and the reserve it must respect are those of the same event. In scenario E the reserve is unknown to the operator, who assumes the spare flow of a "
        "healthy network at standby; in all other scenarios the operator knows the spare flow and the reserve rule limits the tool's flow to it. The network parameters and the network "
        "quantities in each scenario are given in Section B1 and <<T:B:S12>> of the Supplementary Information." % t("scn")))
A(("table", "%s. Emergency scenarios of the firewater network (assumed). Valve isolation is demanded in every scenario; firefighting demand is concurrent." % t("scn"),
   ["Scenario", "Concurrent fire demand", "Fire pumps", "Reserve known to the operator"],
   [["A Normal standby", "none (design fire protected)", "two, rated", "yes"],
    ["B Moderate firefighting", "500–1,000 gpm at 2 junctions", "two, rated", "yes"],
    ["C Major process fire", "1,500–3,000 gpm at 3 junctions", "two, rated", "yes"],
    ["D Degraded pumping", "500–1,000 gpm at 2 junctions", "60–85% capacity; one pump out with probability 0.5", "yes"],
    ["E Degraded pumping, reserve unknown", "as D", "as D", "no (assumes healthy standby)"]],
   [2.3, 2.3, 2.6, 1.6], 16))
A(("h2", "4.3 Valve condition and setting errors"))
A(("p", "The allowable stem torque is taken from the valve's data sheet with a lognormal scatter of 25%%. To represent unverified degradation, the true strength of a stem is reduced by a factor "
        "between 0.6 and 0.9 with probability 0.3 (corrosion, a prior overload). With unknown condition, the relief is set from the data sheet; with verified condition it is set from the actual "
        "allowable torque, measured with a 5%% error. Two setting errors are modeled: a relief set 1.5 times too high, and the baseline chart (twice the median breakaway torque) applied to the "
        "safety-constrained tool, each with a probability between 0 and 0.2 [@Swain1983]."))
A(("h2", "4.4 Uncertainty treatment"))
A(("p", "Monte Carlo sampling uncertainty is reported as Wilson 95%% intervals. It is small (about ±0.04 percentage points at a probability of 1%% with %s draws) and is not the main uncertainty. "
        "The input distributions themselves are uncertain [@PateCornell1996; @Kiureghian2009; @Aven2016]. An outer loop therefore samples %s sets of assumptions, each a perturbation of the nominal "
        "distributions (breakaway torque and stem strength scaled, torque scatter widened, surge, seizure probability and efficiencies varied; ranges in Section B4 of the Supplementary Information), and an inner loop "
        "of %s draws evaluates the safety-constrained tool in scenario B for each set. The spread of the outer loop is the parameter uncertainty of the conclusions."
        % (n(P["meta"]["n"]), n(OUT["n_outer"]), n(OUT["n_inner"]))))


A(("h2", "4.5 Verification, timing, consequences and common causes"))
A(("p", "Five verification architectures are compared (%s): operator judgement of the completed stroke (V0), a count of motor revolutions (V1), an independent stem-position sensor (V2), "
        "V2 with a check of the valve's identity (V3), and V3 with process evidence such as downstream pressure or flow (V4). Each detects a different subset of the failure modes: a stalled "
        "partial stroke (judged complete by an operator in %s of cases), coupling slip (probability %s), a leaking seat at the closed position (%s, or %s for the legacy class) and operation "
        "of the wrong valve (%s at nominal workload). A negative indication triggers one recovery attempt (re-engagement, re-stroke or operation of the correct valve) if time remains; a "
        "leaking seat cannot be recovered by the tool. All of these probabilities are assumptions of this study." % (t("arch"), pc(PAR["p_misjudge"], 0), pc(PAR["p_slip"], 0),
        pc(PAR["p_leak"], 0), pc(PAR["p_leak_legacy"], 0), pc(PAR["p_wrong"], 0))))
A(("table", "%s. Verification architectures: failure modes each detects and its assumed time at nominal workload." % t("arch"),
   ["Architecture", "Partial stroke", "Coupling slip", "Wrong valve", "Seat leak", "Time, min"],
   [["V0 operator judgement", "70% detected", "no", "no", "no", n(PAR["t_ver"]["V0"], 1)], ["V1 motor turn count", "98% detected", "no", "no", "no", n(PAR["t_ver"]["V1"], 1)],
    ["V2 stem-position sensor", "yes (sensor error 0.5-1%)", "yes", "no", "no", n(PAR["t_ver"]["V2"], 1)], ["V3 position + identity", "yes", "yes", "98% detected", "no", n(PAR["t_ver"]["V3"], 1)],
    ["V4 V3 + process evidence", "yes", "yes", "98% detected", "80% detected", n(PAR["t_ver"]["V4"], 1)]], [2.2, 1.6, 1.0, 1.1, 1.0, 0.8], 15))
A(("p", "The total time of an intervention is"))
A(("eq", r"T_{\mathrm{total}} = T_{\mathrm{response}} + T_{\mathrm{deployment}} + T_{\mathrm{actuation}} + T_{\mathrm{verification}} + T_{\mathrm{recovery}}", "3"))
A(("p", "with the actuation time taken from the tool model, a lognormal response time (median %s min), a deployment time uniform between %s and %s min, and W = {T_total ≤ H}, where the time "
        "to escalation H is lognormal with a median of %s min (%s min in the major-fire scenario) [@Swain1983; @Kirwan1994]. For an exponential response time with mean μ, a fixed remaining time "
        "t0 and window H, and success probabilities p0 without and p1 > p0 with verification that adds a delay d, the probabilities of timely success are B0 = p0 G(H − t0) and "
        "B1 = p1 G(H − t0 − d) with G(t) = 1 − exp(−t/μ). Verification is worth its delay while B1 > B0, i.e. while d is below"
        % (n(PAR["resp_med"]), n(PAR["dep_lo"]), n(PAR["dep_hi"]), n(PAR["H_med"]), n(PAR["H_med_C"]))))
A(("eq", r"d^{*} = H - t_{0} + \mu \ln\left[1 - \frac{p_{0}}{p_{1}}\left(1 - e^{-(H - t_{0})/\mu}\right)\right]", "4"))
A(("p", "a closed-form instance of the value-of-information trade-off [@Howard1966] under simplifying assumptions (independent timing and success, recovery charged no time). Its value lies in "
        "the structure: d* grows with the window and with the relative gain p1/p0, and falls to zero when the window barely covers the intervention. Section 6.7 tests it in the full model."))
A(("p", "Consequences are evaluated by an event tree [@CCPS_CPQRA; @Andrews2000] with dimensionless losses rather than invented costs. A failure to isolate in time escalates with probability "
        "%s (loss 1); an isolation completed after the window carries half of that loss; a false isolation carries an additional %s because no alternative is attempted; a refused demand or a "
        "detected failure turns to an alternative means that succeeds with probability %s within %s to %s min; stem over-torque, damage and firefighting impairment add %s, %s and %s. For a "
        "policy π the expected loss is"
        % (n(PAR["q_esc"], 1), pc(PAR["kappa_FI"], 0), n(PAR["p_alt"], 1), n(PAR["alt_lo"]), n(PAR["alt_hi"]), n(PAR["L_T"], 2), n(PAR["L_D"], 2), n(PAR["L_F"], 2))))
A(("eq", r"R(\pi) = \sum_{i} P(E_{i} \mid \pi) \sum_{j} P(C_{j} \mid E_{i}, \pi)\, L_{j}, \qquad \Delta R = R_{\mathrm{alternative}} - R(\pi)", "5"))
A(("p", "and ΔR > 0 is a modelled reduction of expected loss relative to relying on the alternative alone. Common causes [@Mosleh1998] are represented by a shared emergency-severity variable "
        "Z, shifted by scenario, that is coupled through a Gaussian copula with correlation ρ (nominal %s) to the response and deployment times, the time to escalation, the probability of "
        "operating the wrong valve, the verification time and the probability that a refused demand is served anyway (rule bypass under workload, %s at nominal severity). Four hypotheses "
        "were stated before the experiments were run: H1, independent verification reduces false isolation; H2, verification has a finite time-benefit crossover that the analytical boundary "
        "predicts; H3, common-cause coupling shrinks the region in which the intervention is beneficial; H4, screening deployment by the available time improves the modelled outcome relative "
        "to the mechanical-only derated rule." % (n(PAR["rho"], 1), pc(PAR["p_bypass"], 0))))

# ===================================================================================================== 5 verification
A(("h1", "5. Verification"))
mo = [r for r in MOC["classical"]]
dev = max(abs(r["moc"] - r["classical"]) / r["classical"] for r in mo)
A(("p", "Four checks support the model. (i) The surge model reproduces the Joukowsky and Michaud relations exactly when evaluated by a method-of-characteristics transient solution (largest "
        "relative difference %s), and it was conservative in %s of 300 random cases of the transient comparison (Supplementary Information, Section A4.3, <<F:A:A3>> and <<TR:A:S12-S13>>). (ii) With every mechanism added to the first-order "
        "concept model switched off, the tool model reproduces that model exactly, and each mechanism was switched on in turn to show its effect. (iii) The network solver reproduces the analytic "
        "solution of two parallel pipes fed by a pump to machine precision. (iv) The flow-test curve of the tool model, with the static pressure and the 20 psi flow taken from the network, reproduces "
        "the pressure computed by the network at the tool connection with a median largest deviation of %s of the static pressure (95th percentile %s; %s cases at standby and during moderate fire "
        "demand). The simplified supply representation is therefore adequate for the pressure at the tool; what the network adds is the reserve and its dependence on the state of the system."
        % (pc(dev, 1) if dev > 1e-6 else "below 0.01%", pc(R["moc"]["compare"]["model_ge_moc"], 0),
           pc(BEN["max_rel_error_median"], 1), pc(BEN["max_rel_error_p95"], 1), n(BEN["n"]))))

# ===================================================================================================== 6 results
A(("h1", "6. Results"))
A(("h2", "6.1 Isolation capability and equipment integrity"))
ciB = CI["designs"]["baseline (chart 2x median, no accumulator)"]
A(("p", "With the simplified supply model, the baseline tool completed %s of strokes but exceeded the allowable stem torque in %s (95%% interval %s to %s), mostly through the surge on stall "
        "(median %s psi). The safety-constrained configuration reduced over-torque to %s (%s to %s) and completed %s of strokes without it (%s). The price of integrity is isolation capability: "
        "in the design search (accumulator and creep family, in-sample estimates on 15,000 draws), the best safe-stroke probability was %s, %s, %s and %s when the over-torque limit was 0.5%%, "
        "1%%, 2%% and 5%%. The selected design is not the 1%% entry of this list: it was chosen so that the upper 95%% confidence limit of its in-sample over-torque estimate, not the estimate itself, "
        "stayed below 1%%, and it was then re-evaluated on independent draws, giving the %s quoted above. The 1%% limit is an illustrative research constraint, not an accepted industrial "
        "criterion; the trade-off, not a particular threshold, is the result."
        % (p1(B0["success"]["p"], 1), p1(ciB["p"], 1), p1(ciB["lo"], 1), p1(ciB["hi"], 1), n(R["surge"]["median_psi"]), p1(ST["overtorque"], 2), p1(ST["lo"], 2), p1(ST["hi"], 2),
           p1(ST["safe"], 1), "Supplementary <<F:A:A5>>", p1(lim_safe[0], 1), p1(lim_safe[1], 1), p1(lim_safe[2], 1), p1(lim_safe[3], 1), p1(ST["safe"], 1))))
A(("h2", "6.2 Joint safety-barrier outcomes in emergency scenarios"))
rows = []
for s in SCN:
    for k, lab in ((BASE_K, "baseline"), (REC_K, "constrained")):
        j = SC[s][k]
        rows.append([s.split(" ")[0] + " " + lab, p1(j["S"]["p"], 1), p1(j["T"]["p"], 1), p1(j["F"]["p"], 1), p1(j["acceptable"]["p"], 1), p1(j["impairment"]["p"], 1),
                     n(j["volume_L_median"]) if j["volume_L_median"] else "–", n(j["minutes_median"], 1) if j["minutes_median"] else "–"])
A(("p", "%s and %s give the joint outcomes. In scenarios A to C the network kept a large reserve (median spare flow %s, %s and %s gpm; %s), and the tool's withdrawal of at most %s gpm did "
        "not violate it in any draw. The baseline and the constrained configuration then isolated valves acceptably at similar rates (%s and %s in scenario A), but they failed differently: the "
        "baseline impaired a barrier, almost always the stem, in %s of interventions, the constrained tool in %s. The acceptable-intervention probability alone therefore hides the main benefit of "
        "the constraint; the impairment probability shows it. A concurrent major fire (scenario C) lowered the static pressure at the tool connection (median %s psi against %s psi at standby) but "
        "changed the outcomes little, because the tool needs far less pressure and flow than the network provides."
        % (t("joint"), f("scenarios"), n(NET["A normal standby"]["Qspare"]["p50"]), n(NET["B moderate firefighting"]["Qspare"]["p50"]), n(NET["C major process fire"]["Qspare"]["p50"]), f("network"),
           n(D["q"]), p1(SC["A normal standby"][BASE_K]["acceptable"]["p"], 1), p1(SC["A normal standby"][REC_K]["acceptable"]["p"], 1),
           p1(SC["A normal standby"][BASE_K]["impairment"]["p"], 1), p1(SC["A normal standby"][REC_K]["impairment"]["p"], 1),
           n(NET["C major process fire"]["Ps"]["p50"]), n(NET["A normal standby"]["Ps"]["p50"]))))
sD, sE = SC["D degraded pumping"], SC["E degraded pumping, reserve unknown"]
sDn = sD[NORULE_K]
A(("p", "Degraded pumping changed the picture, mainly because the network itself was deficient. With one pump out or both running at 60 to 85%% of capacity, the network could not "
        "deliver the protected demand at 100 psi in %s of realizations even before the tool was connected (median lowest pressure at the protected junctions %s psi; median spare flow "
        "%s gpm). Three outcomes must therefore be separated: a pre-existing deficiency of the network; the event F, tool withdrawal beyond the available reserve; and the incremental "
        "loss of pressure that the tool causes at the protected junctions, $\\Delta P_{\\mathrm{loss}} = P_{\\mathrm{without\\ tool}} - P_{\\mathrm{with\\ tool}}$, computed by solving the network "
        "with and without the tool's flow. Most F events in scenarios D and E occurred in a network that was already deficient; the tool by itself turned an adequate network into a "
        "deficient one in %s (D, without the reserve rule) and %s (E) of interventions, and the median incremental loss was %s psi (95th percentile %s psi); the separation for every "
        "scenario and configuration is given in Supplementary <<T:B:S13b>>."
        % (p1(sE[REC_K]["pre_existing_deficiency"], 0), n(sE[REC_K]["p_prot_median_without_tool"]), n(NET["D degraded pumping"]["Qspare"]["p50"]),
           p1(sDn["induced_deficiency"], 1), p1(sE[REC_K]["induced_deficiency"], 1), n(sE[REC_K]["dP_median_psi"], 1), n(sE[REC_K]["dP_p95_psi"], 1))))
A(("p", "Where the operator knew the reserve (scenario D), the reserve rule reduced the tool's flow to the spare flow, mostly zero, and the intervention failed safely: acceptable "
        "isolation fell to %s, and impairment, now almost entirely stem over-torque, stayed at %s. Without the rule the same tool exceeded the reserve in %s of interventions. Where the "
        "reserve was unknown (scenario E), the operator relied on the spare flow of a healthy system, the tool ran, and its withdrawal exceeded the available reserve in %s of interventions "
        "while isolation was achieved acceptably in only %s. In this model the tool rarely created the firefighting deficiency; mostly it drew a further %s psi (median) from a "
        "fire-protection barrier that was already failing, without the operator knowing. Knowing the reserve is what separates a safe failure from that hidden contribution [@Paschal2022]."
        % (p1(sD[REC_K]["acceptable"]["p"], 1), p1(sD[REC_K]["impairment"]["p"], 1), p1(sDn["F"]["p"], 0), p1(sE[REC_K]["F"]["p"], 0), p1(sE[REC_K]["acceptable"]["p"], 1),
           n(sE[REC_K]["dP_median_psi"], 1))))
A(("p", "The %s valve draws of each scenario share %s network realizations, so outcomes are correlated within a realization and ordinary binomial intervals understate the "
        "uncertainty. Intervals from a bootstrap over network realizations are therefore reported in Supplementary <<T:B:S13>>, which also gives the outcomes of every configuration; they are narrow for the stem events (for example, "
        "over-torque of the constrained tool in scenario B, %s to %s) and wide for the network events (reserve violation in scenario E, %s to %s)."
        % (n(P["meta"]["n"]), n(P["meta"]["n_net"]), p1(SC["B moderate firefighting"][REC_K]["cluster_ci"]["T"][0], 2), p1(SC["B moderate firefighting"][REC_K]["cluster_ci"]["T"][1], 2),
           p1(sE[REC_K]["cluster_ci"]["F"][0], 0), p1(sE[REC_K]["cluster_ci"]["F"][1], 0))))
A(("table", "%s. Joint outcomes per intervention by scenario (%s draws each): stroke completed (S), allowable stem torque exceeded (T), firefighting reserve violated (F), acceptable intervention and "
            "barrier impairment (Eq. 1), median water used and stroking time of completed strokes. Binomial 95%% intervals are within ±0.3 percentage points; intervals that account for the "
            "shared network realizations are given in Supplementary <<T:B:S13>>." % (t("joint"), n(P["meta"]["n"])),
   ["Scenario, configuration", "S", "T", "F", "Accept-able", "Impair-ment", "Water, L", "Minutes"], rows, [2.1, 0.75, 0.75, 0.75, 1.05, 1.1, 0.9, 0.85], 15))
A(("fig", "PSP_scenarios.png", "%s. Acceptable intervention, stem over-torque and firefighting-reserve violation by scenario for the baseline configuration, the safety-constrained configuration and the "
        "safety-constrained configuration without the reserve rule." % f("scenarios"), 6.6))
A(("fig", "PSP_network.png", "%s. (a) Pressure at the tool connection against the tool's withdrawal: network solution (solid) and the flow-test curve of the tool model (dashed) for four network "
        "realizations. (b) Spare flow at the tool connection by scenario (median and 5th to 95th percentiles) with the tool's flow limit." % f("network"), 6.4))

A(("h2", "6.3 The error of assuming independent barriers"))
ind = [(s, k, SC[s][k]) for s in SCN for k in (BASE_K, REC_K)]
maxe = max(abs(j["acceptable"]["p"] - j["acceptable_if_independent"]) for _, _, j in ind)
A(("p", "Multiplying the marginal probabilities of S, T, F and D, as an independence assumption would, misestimated the acceptable-intervention probability by at most %s percentage points "
        "across the scenarios. The error was largest where the events are most strongly coupled: in scenario E the product gave %s for the constrained tool against %s computed jointly, and for the "
        "baseline the product overestimated impairment by about %s percentage points in scenario A because over-torque and stem damage are nested events. The dependencies that matter most, however, "
        "enter before the outcome events are formed: the supply pressure and the reserve both follow from the state of the same network, and only a joint simulation represents that."
        % (pp(maxe, 1), p1(sE[REC_K]["acceptable_if_independent"], 1), p1(sE[REC_K]["acceptable"]["p"], 1),
           pp(SC["A normal standby"][BASE_K]["impairment_if_independent"] - SC["A normal standby"][BASE_K]["impairment"]["p"], 1))))

A(("h2", "6.4 Valve condition and setting errors"))
cu, cv, ci0, cvi = COND["unknown condition (data sheet setting)"], COND["verified condition (measured allowable)"], COND["data sheet, intact stems"], COND["verified, intact stems"]
er = COND["setting errors"]
A(("p", "Unverified stem degradation was the largest single threat to equipment integrity (%s). With 30%% of stems weakened by up to 40%% and the relief set from the data sheet, over-torque rose "
        "from %s to %s. Verifying the actual allowable torque removed it (%s) at a cost in isolation (acceptable intervention %s against %s), because a weaker stem must be given a lower relief. The "
        "trade-off is steep: recalibrating the relief to keep over-torque near 1%% for a stem at 0.9, 0.7 and 0.5 times its data-sheet strength reduced acceptable interventions to %s, %s and %s, "
        "whereas leaving the setting unchanged gave over-torque probabilities of %s, %s and %s (%s). Maintaining the same nominal safety constraint as equipment degrades costs isolation capability; "
        "not maintaining it costs equipment. Setting errors had a smaller, proportional effect: a relief set 1.5 times too high in 5%%, 10%% and 20%% of interventions raised over-torque to %s, %s and "
        "%s; applying the baseline chart by mistake raised it to %s, %s and %s (Supplementary <<T:B:S14>>; the derating results for every stem-strength factor are in <<T:B:S15>>)."
        % (t("cond"), p1(ci0["T"]["p"], 1), p1(cu["T"]["p"], 1), p1(cv["T"]["p"], 2), p1(cv["acceptable"]["p"], 1), p1(cu["acceptable"]["p"], 1),
           p1(acc_d[0.9]["recalibrated"]["acceptable"], 1), p1(acc_d[0.7]["recalibrated"]["acceptable"], 1), p1(acc_d[0.5]["recalibrated"]["acceptable"], 1),
           p1(acc_d[0.9]["unchanged_setting"]["T"], 1), p1(acc_d[0.7]["unchanged_setting"]["T"], 1), p1(acc_d[0.5]["unchanged_setting"]["T"], 1), f("cond"),
           p1(er["x1.5 setting, p=0.05"]["T"]["p"], 1), p1(er["x1.5 setting, p=0.10"]["T"]["p"], 1), p1(er["x1.5 setting, p=0.20"]["T"]["p"], 1),
           p1(er["wrong chart, p=0.05"]["T"]["p"], 1), p1(er["wrong chart, p=0.10"]["T"]["p"], 1), p1(er["wrong chart, p=0.20"]["T"]["p"], 1))))
A(("table", "%s. Valve condition and relief-setting errors, safety-constrained configuration, scenario A (%s draws)." % (t("cond"), n(P["meta"]["n"])),
   ["Case", "S", "T", "Acceptable", "Impairment"],
   [[k, p1(v["S"]["p"], 1), p1(v["T"]["p"], 2), p1(v["acceptable"]["p"], 1), p1(v["impairment"]["p"], 2)] for k, v in
    [("Intact stems, data-sheet setting", ci0), ("Intact stems, verified setting", cvi), ("Degraded stems, data-sheet setting", cu), ("Degraded stems, verified setting", cv),
     ("Relief 1.5 x too high in 10% of settings", er["x1.5 setting, p=0.10"]), ("Baseline chart applied in 10% of settings", er["wrong chart, p=0.10"])]],
   [3.0, 0.9, 0.9, 1.0, 1.0], 16))

A(("h2", "6.5 Parameter uncertainty"))
pr = OUT["prcc_T"]
top = sorted(pr.items(), key=lambda kv: -abs(kv[1]))[:3]
lab = {"allow_mult": "stem strength", "eff_shift": "motor and gearbox efficiency", "surge_mult": "surge magnitude", "torque_mult": "breakaway torque", "sigma_add": "torque scatter", "seize_mult": "seizure probability"}
A(("p", "Across %s plausible sets of input assumptions, the over-torque probability of the safety-constrained tool in scenario B had a median of %s, with 5th and 95th percentiles of %s and %s; "
        "in %s of the assumption sets it exceeded 1%% (%s). The acceptable-intervention probability ranged from %s to %s. The narrow Monte Carlo intervals of Sections 6.1 to 6.4 therefore describe "
        "the model under its nominal assumptions, not the uncertainty about real facilities. The assumptions that mattered most were %s (partial rank correlation %s), %s (%s) and %s (%s): the "
        "true strength of the stem and the efficiency of the drive determine how much torque a given relief pressure produces relative to what the stem can carry."
        % (n(OUT["n_outer"]), p1(OUT["T"]["p50"], 2), p1(OUT["T"]["p5"], 2), p1(OUT["T"]["p95"], 1), p1(OUT["T"]["frac_above_1pct"], 0), f("cond"),
           p1(OUT["acceptable"]["p5"], 0), p1(OUT["acceptable"]["p95"], 0), lab[top[0][0]], n(top[0][1], 2), lab[top[1][0]], n(top[1][1], 2), lab[top[2][0]], n(top[2][1], 2))))
A(("fig", "PSP_condition_uncertainty.png", "%s. (a) Over-torque and acceptable intervention against the true strength of the stem relative to its data sheet, with the relief left at the "
        "data-sheet setting or recalibrated to keep over-torque near 1%%. (b) Over-torque probability of the safety-constrained configuration for %s sets of input assumptions (outer loop; dashed: "
        "the illustrative 1%% constraint)." % (f("cond"), n(OUT["n_outer"])), 6.4))


A(("h2", "6.6 Sensitivity to the firewater network"))
nb, nd_ = "B moderate firefighting", "D degraded pumping"
worst_b = max(NS, key=lambda c: NS[c][nb]["pre_existing"])
A(("p", "The conclusions about healthy and degraded networks rest on one representative ring. A one-at-a-time sensitivity study (illustrative research cases, not design "
        "recommendations; %s network realizations and %s valve draws per case) varied the main diameter (8, 10 and 12 in), the protected design flow (2,000, 2,500 and 3,000 gpm), the "
        "required pressure (60, 80 and 100 psi), the ring length (1,000, 2,000 and 3,000 m) and the number of fire pumps (one or two) (Supplementary <<T:B:S17>>). With healthy pumps and "
        "moderate fire demand, the network was deficient before the tool was connected in at most %s of realizations in any case (largest: %s), and the tool without the reserve rule "
        "exceeded the reserve in at most %s of interventions. With degraded pumping the pre-existing deficiency ranged from %s to %s across the cases and governed the reserve outcomes in "
        "every case; the tool's own incremental pressure loss stayed between %s and %s psi (medians). The qualitative conclusion, that the state of the network matters more than the "
        "tool's withdrawal, held across all cases; the quantitative shares depend on the network and must be evaluated for a given facility."
        % (n(120), n(P["meta"]["n"] // 4), p1(max(NS[c][nb]["pre_existing"] for c in NS), 0), worst_b, p1(max(NS[c][nb]["norule_F"] for c in NS), 1),
           p1(min(NS[c][nd_]["pre_existing"] for c in NS), 0), p1(max(NS[c][nd_]["pre_existing"] for c in NS), 0),
           n(min(NS[c][nd_]["norule_dP_median"] for c in NS), 1), n(max(NS[c][nd_]["norule_dP_median"] for c in NS), 1))))


A(("h2", "6.7 Verification, timing and consequences"))
A(("p", "H1 was supported (%s, %s). Under the derated rule and over the scenario mix, operator judgement confirmed isolation falsely in %s of all demands, mostly stalled partial strokes "
        "taken as complete; a turn count reduced this to %s, a stem-position sensor to %s, the identity check to %s and process evidence to %s. Timely confirmed isolation did not follow the "
        "same order: it was highest for the turn count (%s) and lowest for the slowest architecture (V4, %s), because every minute spent verifying is a minute of the window. In the consequence "
        "model the reduction of expected loss relative to the alternative alone was %s for V0 and %s to %s for V1 to V3; process evidence was slightly worse (%s) because of its time cost. "
        "Positive verification of the closed position does not establish leak-tight isolation; only V4 detected seat leaks."
        % (t("archres"), f("verif"), p1(AR["V0"]["FI"], 1), p1(AR["V1"]["FI"], 1), p1(AR["V2"]["FI"], 1), p1(AR["V3"]["FI"], 1), p1(AR["V4"]["FI"], 2), p1(AR["V1"]["TI"], 1),
           p1(AR["V4"]["TI"], 1), n(AR["V0"]["dR"], 3), n(min(AR[a]["dR"] for a in ("V1", "V2", "V3")), 3), n(max(AR[a]["dR"] for a in ("V1", "V2", "V3")), 3), n(AR["V4"]["dR"], 3))))
rowsA = []
for pol, nm in (("always", "Always"), ("strict", "Strict"), ("derated", "Derated")):
    for a in ("V0", "V3", "V4"):
        x = ARS[pol][a]
        rowsA.append(["%s, %s" % (nm, a), p1(x["served"], 1), p1(x["TI"], 1), p1(x["FI"], 2), p1(x["LATE"], 1), p1(x["imp"], 2), n(x["dR"], 3)])
A(("table", "%s. Deployment rule and verification architecture over the scenario mix: share of demands served, timely confirmed isolation, false isolation, late isolation, barrier impairment "
            "(shares of all demands) and the reduction of expected loss relative to the alternative alone (dimensionless; larger is better). %s draws per scenario." % (t("archres"), n(V["meta"]["n"])),
   ["Rule, architecture", "Served", "Timely confirmed", "False isolation", "Late", "Impairment", "ΔR"], rowsA, [1.6, 0.9, 1.1, 1.0, 0.8, 1.0, 0.8], 15))
A(("fig", "PSP_verification.png", "%s. (a) False isolation and timely confirmed isolation for the five verification architectures (derated rule, scenario mix). (b) Reduction of the expected "
        "loss relative to relying on the alternative means alone." % f("verif"), 6.4))
A(("p", "H2 was supported in form but not in magnitude (%s). In a simplified simulation with exactly the assumptions of Eq. (4), the delay at which verification stopped paying off agreed with d* "
        "within %s min for windows of 15 to 45 min. In the full model, with lognormal response, variable deployment and actuation times, recovery that costs time and common-cause coupling, the "
        "tolerable added delay was much shorter: %s min for a 30-minute and %s min for a 45-minute median window, and in a 15-minute window the position-and-identity check was already worse than "
        "operator judgement at its nominal 3 minutes. The analytical boundary is therefore an upper bound on the time that verification may take, and the bound tightens sharply as the window "
        "approaches the time the intervention itself needs."
        % (f("cross"), n(sim_err, 2), n(cx30["d_cross"], 1), n([r for r in CX["full"] if r["H"] == 45.0][0]["d_cross"], 1))))
A(("fig", "PSP_crossover.png", "%s. Value of verification against its time cost. (a) Simplified model with the assumptions of Eq. (4): timely confirmed isolation with verification (solid) against "
        "the added verification time, the level without verification (dotted) and the analytical boundary d* (dashed), for four windows. (b) Full model: position-and-identity verification "
        "(V3, solid) against the added time, and operator judgement (V0, dotted)." % f("cross"), 6.4))
cc0, cc9 = CC["0.0"], CC["0.9"]
A(("p", "H3 was not supported within the modelled ranges (%s). Raising the common-cause correlation from 0 to 0.9 changed timely confirmed isolation by about one percentage point "
        "or less (V3: %s and %s; V0: %s and %s) and left the classification of the risk-benefit map unchanged (beneficial cells: %s at ρ = 0.5 and %s at ρ = 0.9). The map, over the median "
        "time to escalation and the success probability of the alternative means, with %s sets of uncertain consequence weights, shows where the difference lies instead: with operator "
        "judgement alone %s of 35 cells were beneficial, against %s with position and identity verification. Without verification the intervention was counterproductive where the window "
        "was long and the alternative reliable, because a false confirmation stops an alternative that would have succeeded, and conditional where the window was so short that nothing "
        "worked reliably; with verification it was conditional only for the longest windows with a 90%% reliable alternative. H4 was not supported either: screening deployment by the "
        "estimated time margin lowered the reduction of expected loss from %s to %s on independent seeds, because in the major-fire scenario even a late or uncertain attempt was better than "
        "relying on the alternative alone under the assumed weights. Both negative results depend on the assumed parameters and are reported as such."
        % (f("phase"), p1(cc0["V3"]["TI"], 1), p1(cc9["V3"]["TI"], 1), p1(cc0["V0"]["TI"], 1), p1(cc9["V0"]["TI"], 1), phc["V3, rho 0.5"]["beneficial"], phc["V3, rho 0.9"]["beneficial"],
           n(24), phc["V0, rho 0.5"]["beneficial"], phc["V3, rho 0.5"]["beneficial"],
           n(SCR["mechanical-only (derated rule)"]["dR"], 3), n(SCR["consequence-aware screening"]["dR"], 3))))
A(("fig", "PSP_phase.png", "%s. Risk-benefit maps of the derated rule against relying on the alternative means alone, over the median time to escalation and the success probability of the "
        "alternative: beneficial (expected loss lower in at least 90%% of %s assumption sets and impairment at most 1%%), counterproductive (higher in at least 90%%) or conditional. Panels: "
        "operator judgement (V0) and position-and-identity verification (V3) at ρ = 0.5, and V3 at ρ = 0.9. Illustrative; the boundaries depend on the assumed consequence weights." % (f("phase"), n(24)), 6.6))

# ===================================================================================================== 7 decision framework
ag = RULE["aggregate"]
A(("h1", "7. Operational decision framework"))
A(("p", "The results suggest a conditional deployment rule (%s). Firewater should be drawn for valve actuation only if the reserve at the time of use is known (Q1) and covers the tool's flow "
        "limit while the design fire flow remains available (Q2); otherwise a dedicated source such as a fire truck not needed for fire attack, or another means of isolation, is used. The relief is "
        "set from a verified allowable stem torque (Q3); when the stem's condition cannot be verified, the tool is used with a derated setting or not at all. The rule is a proposal for concept-stage "
        "screening and emergency planning, not a validated operating procedure [@CCPS_RBPS; @IEC61511]." % f("decision")))
A(("fig", "PSP_decision.png", "%s. Proposed conditional deployment framework for firewater-powered emergency valve actuation (conceptual; not a validated operating procedure)." % f("decision"), 5.6))
A(("p", "The rule was evaluated on random-number streams used nowhere else, over a mix of the five scenarios (weights %s) with %s of valves verifiable before use and 30%% of stems degraded "
        "(%s). Deploying on every demand served all demands and ended acceptably in %s of them, but impaired a barrier in %s. The strict rule deployed the tool on %s of demands; when it deployed, "
        "the intervention was acceptable in %s and impaired a barrier in %s. The derated variant, which also serves unverified valves with a relief set for a stem at 0.6 of its data-sheet strength, "
        "deployed on %s of demands, was acceptable in %s of them and impaired a barrier in %s. The rules convert hidden impairments into explicit refusals, and the refused demands must be met by "
        "the alternatives of %s. No impairment event was observed under the strict rule; this does not establish a zero probability. A one-sided 95%% upper bound on the impairment "
        "probability per deployment is %s if every deployed draw is treated as independent and %s if draws sharing a network realization are treated as one observation, the conservative "
        "limit for the scenario-stratified, clustered sampling used here. Results and bounds for each scenario are given in Supplementary <<T:B:S16>>."
        % (", ".join("%s %s" % (k.split(" ")[0], pc(v, 0)) for k, v in RULE["scenario_weights"].items()), pc(RULE["share_verified"], 0), t("rule"),
           p1(ag["always"]["acceptable"], 1), p1(ag["always"]["impaired"], 1), p1(ag["strict"]["served"], 1), p1(ag["strict"]["acceptable_given_deployed"], 1),
           p1(ag["strict"]["impaired_given_deployed"], 2), p1(ag["derated"]["served"], 1), p1(ag["derated"]["acceptable_given_deployed"], 1), p1(ag["derated"]["impaired_given_deployed"], 2),
           t("alt"), p1(ag["strict"]["ub_draws_given_deployed"], 3), p1(ag["strict"]["ub_clusters_given_deployed"], 2))))
A(("table", "%s. Deployment rules over the scenario mix (safety-constrained configuration): share of isolation demands served by the tool, acceptable interventions and barrier impairments as "
            "shares of all demands and of deployments." % t("rule"),
   ["Rule", "Served", "Acceptable (all demands)", "Impaired (all demands)", "Acceptable | deployed", "Impaired | deployed"],
   [[nm, p1(ag[k]["served"], 1), p1(ag[k]["acceptable"], 1), p1(ag[k]["impaired"], 2), p1(ag[k]["acceptable_given_deployed"], 1), p1(ag[k]["impaired_given_deployed"], 2)]
    for k, nm in (("always", "Always deploy"), ("strict", "Strict (Q1-Q3)"), ("derated", "Derated (Q1, Q2; derated if Q3 fails)"))],
   [2.6, 0.9, 1.3, 1.3, 1.3, 1.3], 16))


sv = ["0.05", "0.10", "0.15", "0.20", "0.30"]
A(("p", "The rules assume that the allowable torque of a verified stem is known within 5%%. %s repeats the evaluation with verification errors of 5 to 30%%. Impairment under the strict "
        "rule rose from %s to %s of all demands as the error grew to 30%%, and under the derated rule from %s to %s; acceptable interventions changed little. The rules remain useful "
        "with imperfect verification, but their protection degrades with it, and the verification error is itself a quantity that a deployment plan would have to establish."
        % (t("verif"), p1(RV["0.05"]["strict"]["impaired"], 3), p1(RV["0.30"]["strict"]["impaired"], 2), p1(RV["0.05"]["derated"]["impaired"], 3), p1(RV["0.30"]["derated"]["impaired"], 2))))
A(("table", "%s. Deployment rules under imperfect stem verification (relative error of the verified allowable torque; shares of all isolation demands, scenario mix, %s draws per scenario)."
            % (t("verif"), n(P["meta"]["n"] // 2)),
   ["Verification error", "Strict: acceptable", "Strict: impaired", "Derated: acceptable", "Derated: impaired", "Always: impaired"],
   [[pc(float(k), 0), p1(RV[k]["strict"]["acceptable"], 1), p1(RV[k]["strict"]["impaired"], 3), p1(RV[k]["derated"]["acceptable"], 1), p1(RV[k]["derated"]["impaired"], 3),
     p1(RV[k]["always"]["impaired"], 1)] for k in sv], [1.3, 1.2, 1.2, 1.2, 1.2, 1.2], 16))
A(("h2", "7.1 Trade-off between intervention coverage and barrier protection"))
A(("p", "The two rules are screening policies for this intervention, not risk-optimal procedures. The derated rule served %s of demands and ended acceptably in %s of all demands, about "
        "%s more acceptable interventions than the strict rule in relative terms, at a modelled impairment of %s of all demands; the strict rule served %s with no observed impairment. "
        "Which is preferable depends on what the analysis does not model: the consequence of failing to isolate the inventory, the availability and effectiveness of the alternatives of "
        "%s, and the time each takes. A facility that has a dedicated fire-truck supply or remotely operated isolation for its critical valves can afford the strict rule; one that does "
        "not may prefer the derated rule's coverage. Neither rule is claimed to minimize overall plant risk."
        % (p1(ag["derated"]["served"], 1), p1(ag["derated"]["acceptable"], 1), pc(ag["derated"]["acceptable"] / ag["strict"]["acceptable"] - 1, 0), p1(ag["derated"]["impaired"], 2),
           p1(ag["strict"]["served"], 1), t("alt"))))

# ===================================================================================================== 8 discussion
A(("h1", "8. Discussion and limitations"))
A(("p", "The study supports three general observations about interventions that depend on another protective system. First, an intervention can be assessed only jointly with the barriers it "
        "draws on and acts on: the acceptable-intervention probability of the baseline and the constrained tool was similar, and the difference that matters, how often each impaired a barrier, "
        "appeared only in the joint metric. Second, the protective system's state matters more than the intervention's demand: a well-sized firewater ring absorbed the tool easily even during a "
        "major fire, whereas a degraded one was already unable to meet its protected demand, and the tool then drew a few psi more from a failing barrier; verifying pump status and concurrent "
        "demand is therefore more important than minimizing the tool's flow. Third, knowledge of equipment "
        "condition is a safety function in its own right: an unverified stem turned a constraint met on paper into an over-torque probability several times larger, and parameter uncertainty about "
        "real facilities was larger than any Monte Carlo interval. These observations are consistent with the view that quantitative risk assessment informs decisions through its structure and its "
        "sensitivities more than through point estimates [@Apostolakis2004; @Aven2016]."))
A(("p", "A fourth observation concerns information. Without independent verification, about one demand in %s ended with the operator believing that the inventory was isolated when "
        "it was not, a failure mode that no mechanical or hydraulic improvement removes. Verification removed most of it, but its value was bounded by time: the analytical boundary of Eq. (4) "
        "gives the structure of the trade-off, and the full model shows that in short windows the bound is reached by the time an ordinary check takes. Verification should therefore be "
        "designed for speed as much as for accuracy, and a deployment plan should state the time it allows for verification against the time to escalation of the scenarios it covers."
        % n(1 / AR["V0"]["FI"])))
A(("p", "Any future validation must account for the clustering of trials. Repeated trials on the same valve are not independent trials across valves; with m trials per valve and an "
        "intraclass correlation ρ the effective number of trials is N/(1 + (m − 1)ρ) [@Kish1965]. Demonstrating a false-isolation probability below 1%% at 95%% confidence with zero failures "
        "needs %s independent trials (exact binomial [@Clopper1934]); with 20 trials per valve and ρ = 0.1 it needs %s trials on %s valves (%s). Acceptance criteria and tolerances should be fixed "
        "before such a program starts."
        % (n([r for r in PIL if r["target"] == 0.01 and r["m"] == 1][0]["n_independent"]), n([r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]["n_trials"]),
           n([r for r in PIL if r["target"] == 0.01 and r["m"] == 20 and r["rho"] == 0.1][0]["n_valves"]), t("pilot"))))
A(("table", "%s. Zero-failure demonstration of a false-isolation probability below a target at 95%% confidence: trials needed with independent trials and with m trials per valve and intraclass "
            "correlation ρ (design effect 1 + (m − 1)ρ); illustrative planning values." % t("pilot"),
   ["Target", "Independent trials", "m = 5, ρ = 0.1", "m = 20, ρ = 0.1", "m = 20, ρ = 0.3"],
   [[pc(tg, 1), n([r for r in PIL if r["target"] == tg and r["m"] == 1][0]["n_independent"])] +
    ["%s (%s valves)" % (n(x["n_trials"]), n(x["n_valves"])) for x in [[r for r in PIL if r["target"] == tg and r["m"] == m and r["rho"] == rr][0] for m, rr in ((5, 0.1), (20, 0.1), (20, 0.3))]]
    for tg in (0.01, 0.005, 0.001)], [0.9, 1.2, 1.4, 1.4, 1.4], 16))
A(("p", "The limitations are substantial. All valve, stem, supply and network inputs are assumed distributions; the network is a single representative ring, not a model of a particular "
        "facility; the surge model is a conservative screening model verified against a transient solution but not against measurements; the relief valve is modeled with a set-point scatter and "
        "an override, without its dynamics [@Bukowski2009; @Majdic2021]; human error is represented only by two setting errors with assumed probabilities; and the device has not been built. The "
        "illustrative 1%% over-torque constraint is not an accepted industrial criterion. The decision rule was evaluated on independent random numbers but within the same model, which is a check of "
        "consistency, not a validation. The verification, timing and consequence layer adds assumed probabilities, times and dimensionless losses for which no field data were available, "
        "and its conclusions are conditional on them. %s lists predictions that experiments could falsify; quantitative tolerances for each should be set before testing." % t("pred")))
A(("table", "%s. Testable predictions and future validation." % t("pred"),
   ["Prediction of the model", "Validation method", "Falsified if"],
   [["Surge on stall dominates stem over-torque; an accumulator absorbing 75% of it cuts over-torque by more than half", "Instrumented hydraulic test rig with a stall load", "Measured peak torque with an accumulator is not markedly lower"],
    ["Peak torque at stall follows the relief setting with a bounded override", "Rig with calibrated relief valves", "Override exceeds the modeled range"],
    ["A degraded stem reduces the acceptable isolation capability at a fixed safety constraint", "Controlled valve-load tests on corroded or derated stems", "Capability is maintained without loss of margin"],
    ["Concurrent fire demand in a healthy ring leaves the tool's operation and the reserve unaffected", "Hydraulic network test or calibrated plant model", "Reserve or tap pressure falls appreciably"],
    ["In a degraded network the tool's withdrawal adds only a few psi of pressure loss at the protected nodes, but draws on a reserve that is already exhausted", "Network test with a pump out of service", "Incremental loss much larger, or reserve available"],
    ["Verified valve information reduces over-torque decisively", "Blinded comparison with known valve characteristics", "No reduction"],
    ["Operator judgement confirms isolation falsely in a few percent of interventions; position and identity verification reduces this several-fold", "Drills with blinded partial strokes, slip and wrong-valve set-ups", "False confirmations similar with and without verification"],
    ["Verification stops paying off at a delay well below the analytical bound when the window is short", "Timed drills against scenario windows", "Benefit persists up to the analytical bound"]],
   [3.2, 2.2, 2.3], 15))

# ===================================================================================================== 9 conclusions
A(("h1", "9. Conclusions"))
A(("p", "An emergency intervention that draws on an existing protective system must be judged by the probability that it restores one barrier without impairing another, evaluated jointly. For "
        "firewater-powered emergency valve actuation, the simulations under assumed inputs indicate that a safety-constrained tool can isolate valves without overloading their stems in most "
        "interventions and without threatening the firefighting reserve of a healthy network. Unverified stem condition turns a nominally safe setting into hidden over-torque, and in a "
        "network with degraded pumping an unknown reserve lets the tool draw on a fire-protection barrier that is already failing. A conditional deployment rule that requires a known "
        "reserve and verified equipment condition produced no observed impairment under the sampled conditions, at the cost of fewer isolations; its protection weakens as the "
        "verification error grows, and a zero observed count is not a zero probability. A completed stroke is not a confirmed isolation: without independent verification, false "
        "confirmations of isolation were frequent, and the time that verification takes limits its value in short escalation windows, with the analytical boundary of Eq. (4) as an upper bound. The framework, joint outcome events, an independent model of the shared protective system, scenarios in which demands are correlated, an outer loop over "
        "assumptions and a deployment rule, applies to other interventions that share resources with protective systems; the specific numbers are concept-stage predictions to be tested."))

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
         "<<FR:A:A1-S2>> and <<TR:A:A1-S16>>; Part B (process-safety study; Sections B1 to B6) contains <<TR:B:S12-S17>>: network quantities by scenario, joint outcomes of every "
         "configuration with cluster bootstrap intervals, the separation of pre-existing and tool-induced firewater deficiency, valve condition, setting errors and derating, the "
         "outer loop over the input assumptions, deployment rules by scenario with zero-event bounds, and the network sensitivity study."))
A(("h1", "Use of artificial intelligence"))
A(("p0", "The author used Claude (Anthropic) to assist with writing and testing the simulation code to the author's specification, with figures and with language editing. The author reviewed "
         "all content and takes full responsibility for it."))
A(("refs",))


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
             "S1, S2, ... in order of appearance throughout this document: Part A contains <<FR:A:A1-S2>> and <<TR:A:A1-S16>>, Part B <<TR:B:S12-S17>>."))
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
    fig, tab = {}, {}
    for i, b in enumerate(PS):
        g = "B" if i >= b_start else "A"
        if b[0] == "table":
            m = re.match(r"Table ([AS]\d+b?)\. ", b[1])
            assert m and (g, m.group(1)) not in tab, b[1][:60]
            tab[(g, m.group(1))] = len(tab) + 1
        elif b[0] == "fig":
            m = re.match(r"Fig\. ([AS]\d+)\. ", b[2])
            assert m and (g, m.group(1)) not in fig, b[2][:60]
            fig[(g, m.group(1))] = len(fig) + 1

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

    def ph(s):
        def rep(m):
            kind, g, a, b = m.groups()
            if kind in ("F", "T"):
                return ("Figure S%d" if kind == "F" else "Table S%d") % res(kind, g, a)
            k = kind[0]
            lo, hi = res(k, g, a), res(k, g, b)
            assert hi > lo, m.group(0)
            return ("Figures S%d–S%d" if k == "F" else "Tables S%d–S%d") % (lo, hi)
        return _PH.sub(rep, s)

    for i, b in enumerate(PS):
        PS[i] = _walk(_walk(b, legacy("B" if i >= b_start else "A")), ph)
    for i, b in enumerate(PB):
        PB[i] = _walk(b, ph)
    for blocks in (PS, PB):
        for b in blocks:
            _walk(b, lambda s: (_ for _ in ()).throw(AssertionError("unresolved: " + s[:80])) if "<<" in s else s)
    return fig, tab
