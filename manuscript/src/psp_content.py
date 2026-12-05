# -*- coding: utf-8 -*-
"""Content of the Process Safety Progress manuscript (main text PB, supplementary PS).  Every number comes from results/results.json (tool model)
or results/psp.json (process-safety study)."""
import json
import os
import re

from common import R, ROOT, n, pc, pp

P = json.load(open(os.path.join(ROOT, "results", "psp.json"), encoding="utf-8"))
TITLE_PSP = "Risk-Informed Emergency Valve Actuation Using Industrial Firewater Systems"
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
lim_safe = [max(r["safe"] for r in OPT["allowable|0.75"]["designs"] if r["overtorque"] <= lim) for lim in lims]
MOC = R["moc"]


def A(b):
    PB.append(b)


def S_(b):
    PS.append(b)


# ===================================================================================================== front matter
A(("title", TITLE_PSP))
A(("author", "Leon Sandler"))
A(("small", "Independent Researcher, Northbrook, Illinois, USA"))
A(("small", "ORCID: https://orcid.org/0009-0007-4584-808X"))
A(("small", "Correspondence: sandler.leon@gmail.com"))
A(("blank",))
scA = SC["A normal standby"]
A(("h1", "Abstract"))
A(("p0", "Loss of electrical power or instrument air can prevent the isolation of hazardous inventory when powered valve actuators fail and manual operation is too slow or unsafe. "
          "Industrial firewater systems are a pressurized alternative energy source, but drawing on them couples two safety functions. This study develops a probabilistic framework for "
          "emergency interventions that depend on another protective system and applies it to a portable firewater-powered valve operator. Monte Carlo simulation of the tool, coupled to an "
          "independent hydraulic model of a firewater ring in five emergency scenarios, evaluates valve isolation, stem over-torque and firefighting-reserve violation jointly on the same draws. "
          "A baseline configuration isolated %s of valves but exceeded the allowable stem torque in %s; a safety-constrained configuration reduced over-torque to %s with %s acceptable interventions. "
          "With healthy pumps the tool's withdrawal did not threaten the firefighting reserve; with degraded pumping and an unknown reserve, firefighting capacity was impaired in %s of interventions. "
          "Unverified stem degradation raised over-torque to %s. A conditional deployment rule eliminated barrier impairment in the simulations at the cost of fewer isolations. "
          "Results are concept-stage simulations under assumed input distributions."
          % (p1(scA[BASE_K]["S"]["p"], 0), p1(scA[BASE_K]["T"]["p"], 0), p1(scA[REC_K]["T"]["p"], 1), p1(scA[REC_K]["acceptable"]["p"], 0),
             p1(SC["E degraded pumping, reserve unknown"][REC_K]["F"]["p"], 0), p1(COND["unknown condition (data sheet setting)"]["T"]["p"], 1))))
A(("h1", "Keywords"))
A(("p0", "Loss prevention; Safety barriers; Hydraulic transients; Uncertainty analysis; Protective systems"))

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
A(("p", "This paper provides such a treatment. Its principal contribution is a probabilistic assessment framework for emergency interventions that depend on an existing safety-critical utility. "
        "Rather than treating valve actuation capability and firefighting availability as separate engineering requirements, the framework evaluates their competing demands, together with equipment "
        "integrity and transient mechanical loading, as joint events. Its application to firewater-powered emergency valve actuation identifies the conditions under which an intervention intended "
        "to mitigate a process hazard may instead impair another protective function, and it yields a conditional deployment rule that states which equipment information and hydraulic verification "
        "are required before deployment. The analysis is computational and concept-stage: the input distributions are assumptions, the device has not been built, and the results are framed as testable "
        "predictions (Section 8)."))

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
        "The safety-constrained configuration was selected in a separate design study, summarized in the Supplementary Information (Part A), as the design with the most safe strokes whose "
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
A(("fig", "PSP_barriers.png", "%s. Competing safety barriers in firewater-powered emergency valve actuation. The event that requires isolation is correlated with firefighting demand, and the tool shares "
        "the firewater supply. Outcome events: S (isolation restored), T and D (stem over-torque and damage) and F (firefighting reserve violated)." % f("barriers"), 6.4))

# ===================================================================================================== 4 methodology
A(("h1", "4. Probabilistic modelling methodology"))
A(("h2", "4.1 Tool and valve model"))
A(("p", "Each Monte Carlo draw samples a valve (five classes of gate, butterfly and plug valves, including a class of legacy valves with a 25%% seizure probability), its breakaway torque, its true "
        "allowable stem torque, a supply source, a hose, the efficiencies and leakage of the motor and gearbox, the scatter of the relief set-point, strainer fouling and the parameters of the surge on "
        "stall [@Ghidaoui2005; @Benfer2016; @Majdic2021]. The tool model solves the pressure balance of supply, hose, coupling and motor for the running flow, computes the stall torque limited by the "
        "relief valve, the stroke time and the water used, and computes the peak torque on the stem when the motor stalls at the end of travel or against a valve that does not break free. All inputs "
        "are assumed distributions; none is a measurement, and no published distribution of breakaway torque was found. The model, its equations, input distributions and design study are documented "
        "in the Supplementary Information (Part A); all results use %s draws per case unless stated." % n(P["meta"]["n"])))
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
        "healthy network at standby; in all other scenarios the operator knows the spare flow and the reserve rule limits the tool's flow to it." % t("scn")))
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
        "distributions (breakaway torque and stem strength scaled, torque scatter widened, surge, seizure probability and efficiencies varied; ranges in the Supplementary Information), and an inner loop "
        "of %s draws evaluates the safety-constrained tool in scenario B for each set. The spread of the outer loop is the parameter uncertainty of the conclusions."
        % (n(P["meta"]["n"]), n(OUT["n_outer"]), n(OUT["n_inner"]))))

# ===================================================================================================== 5 verification
A(("h1", "5. Verification"))
mo = [r for r in MOC["classical"]]
dev = max(abs(r["moc"] - r["classical"]) / r["classical"] for r in mo)
A(("p", "Four checks support the model. (i) The surge model reproduces the Joukowsky and Michaud relations exactly when evaluated by a method-of-characteristics transient solution (largest "
        "relative difference %s), and it was conservative in %s of 300 random cases of the transient comparison (Supplementary Information, Part A). (ii) With every mechanism added to the first-order "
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
        "the safe-stroke probability of the best design found was %s, %s, %s and %s when the over-torque limit was 0.5%%, 1%%, 2%% and 5%%. The 1%% limit is an illustrative research constraint, "
        "not an accepted industrial criterion; the trade-off, not a particular threshold, is the result."
        % (p1(B0["success"]["p"], 1), p1(ciB["p"], 1), p1(ciB["lo"], 1), p1(ciB["hi"], 1), n(R["surge"]["median_psi"]), p1(ST["overtorque"], 2), p1(ST["lo"], 2), p1(ST["hi"], 2),
           p1(ST["safe"], 1), f("relief"), p1(lim_safe[0], 1), p1(lim_safe[1], 1), p1(lim_safe[2], 1), p1(lim_safe[3], 1))))
A(("fig", "Fig5_relief_accumulator.png", "%s. (a) Probability of a safe stroke against the probability of over-torque as the relief setting is varied, for relief charts based on the median "
        "breakaway torque and on the allowable stem torque, and without a relief valve. (b) Effect of a hose-side accumulator on safe strokes, over-torque and stem damage (baseline tool)." % f("relief"), 6.4))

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
A(("p", "Degraded pumping changed the picture. With one pump out or both running at 60 to 85%% of capacity, the network could not deliver the design fire flow at 100 psi in most realizations "
        "even without the tool (median spare flow %s gpm). Where the operator knew this (scenario D), the reserve rule reduced the tool's flow to the spare flow, and the intervention failed safely: "
        "acceptable isolation fell to %s, but impairment stayed at %s. Without the rule the same tool impaired firefighting in %s of interventions. Where the reserve was unknown (scenario E), the "
        "operator relied on the spare flow of a healthy system, the tool ran, and firefighting capacity was impaired in %s of interventions while isolation was achieved acceptably in only %s. The "
        "value of knowing the reserve is the difference between a safe failure and a hidden impairment of the fire-protection barrier [@Paschal2022]."
        % (n(NET["D degraded pumping"]["Qspare"]["p50"]), p1(sD[REC_K]["acceptable"]["p"], 1), p1(sD[REC_K]["impairment"]["p"], 1), p1(sD[NORULE_K]["F"]["p"], 0),
           p1(sE[REC_K]["F"]["p"], 0), p1(sE[REC_K]["acceptable"]["p"], 1))))
A(("table", "%s. Joint outcomes per intervention by scenario (%s draws each): stroke completed (S), allowable stem torque exceeded (T), firefighting reserve violated (F), acceptable intervention and "
            "barrier impairment (Eq. 1), median water used and stroking time of completed strokes. Wilson 95%% intervals are within ±0.3 percentage points." % (t("joint"), n(P["meta"]["n"])),
   ["Scenario, configuration", "S", "T", "F", "Acceptable", "Impairment", "Water, L", "Minutes"], rows, [2.4, 0.8, 0.8, 0.8, 1.0, 1.0, 0.9, 0.8], 15))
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
        "%s; applying the baseline chart by mistake raised it to %s, %s and %s."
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
        "the alternatives of %s."
        % (", ".join("%s %s" % (k.split(" ")[0], pc(v, 0)) for k, v in RULE["scenario_weights"].items()), pc(RULE["share_verified"], 0), t("rule"),
           p1(ag["always"]["acceptable"], 1), p1(ag["always"]["impaired"], 1), p1(ag["strict"]["served"], 1), p1(ag["strict"]["acceptable_given_deployed"], 1),
           p1(ag["strict"]["impaired_given_deployed"], 2), p1(ag["derated"]["served"], 1), p1(ag["derated"]["acceptable_given_deployed"], 1), p1(ag["derated"]["impaired_given_deployed"], 2),
           t("alt"))))
A(("table", "%s. Deployment rules over the scenario mix (safety-constrained configuration): share of isolation demands served by the tool, acceptable interventions and barrier impairments as "
            "shares of all demands and of deployments." % t("rule"),
   ["Rule", "Served", "Acceptable (all demands)", "Impaired (all demands)", "Acceptable | deployed", "Impaired | deployed"],
   [[nm, p1(ag[k]["served"], 1), p1(ag[k]["acceptable"], 1), p1(ag[k]["impaired"], 2), p1(ag[k]["acceptable_given_deployed"], 1), p1(ag[k]["impaired_given_deployed"], 2)]
    for k, nm in (("always", "Always deploy"), ("strict", "Strict (Q1-Q3)"), ("derated", "Derated (Q1, Q2; derated if Q3 fails)"))],
   [2.6, 0.9, 1.3, 1.3, 1.3, 1.3], 16))

# ===================================================================================================== 8 discussion
A(("h1", "8. Discussion and limitations"))
A(("p", "The study supports three general observations about interventions that depend on another protective system. First, an intervention can be assessed only jointly with the barriers it "
        "draws on and acts on: the acceptable-intervention probability of the baseline and the constrained tool was similar, and the difference that matters, how often each impaired a barrier, "
        "appeared only in the joint metric. Second, the protective system's state matters more than the intervention's demand: a well-sized firewater ring absorbed the tool easily even during a "
        "major fire, whereas a degraded one could not spare any water, so verifying pump status and concurrent demand is more important than minimizing the tool's flow. Third, knowledge of equipment "
        "condition is a safety function in its own right: an unverified stem turned a constraint met on paper into an over-torque probability several times larger, and parameter uncertainty about "
        "real facilities was larger than any Monte Carlo interval. These observations are consistent with the view that quantitative risk assessment informs decisions through its structure and its "
        "sensitivities more than through point estimates [@Apostolakis2004; @Aven2016]."))
A(("p", "The limitations are substantial. All valve, stem, supply and network inputs are assumed distributions; the network is a single representative ring, not a model of a particular "
        "facility; the surge model is a conservative screening model verified against a transient solution but not against measurements; the relief valve is modeled with a set-point scatter and "
        "an override, without its dynamics [@Bukowski2009; @Majdic2021]; human error is represented only by two setting errors with assumed probabilities; and the device has not been built. The "
        "illustrative 1%% over-torque constraint is not an accepted industrial criterion. The decision rule was evaluated on independent random numbers but within the same model, which is a check of "
        "consistency, not a validation. %s lists predictions that experiments could falsify; quantitative tolerances for each should be set before testing." % t("pred")))
A(("table", "%s. Testable predictions and future validation." % t("pred"),
   ["Prediction of the model", "Validation method", "Falsified if"],
   [["Surge on stall dominates stem over-torque; an accumulator absorbing 75% of it cuts over-torque by more than half", "Instrumented hydraulic test rig with a stall load", "Measured peak torque with an accumulator is not markedly lower"],
    ["Peak torque at stall follows the relief setting with a bounded override", "Rig with calibrated relief valves", "Override exceeds the modeled range"],
    ["A degraded stem reduces the acceptable isolation capability at a fixed safety constraint", "Controlled valve-load tests on corroded or derated stems", "Capability is maintained without loss of margin"],
    ["Concurrent fire demand in a healthy ring leaves the tool's operation and the reserve unaffected", "Hydraulic network test or calibrated plant model", "Reserve or tap pressure falls appreciably"],
    ["Unknown reserve in a degraded network leads to reserve violations", "Network test with a pump out of service", "Reserve maintained without the rule"],
    ["Verified valve information reduces over-torque decisively", "Blinded comparison with known valve characteristics", "No reduction"]],
   [3.2, 2.2, 2.3], 15))

# ===================================================================================================== 9 conclusions
A(("h1", "9. Conclusions"))
A(("p", "An emergency intervention that draws on an existing protective system must be judged by the probability that it restores one barrier without impairing another, evaluated jointly. For "
        "firewater-powered emergency valve actuation, the simulations under assumed inputs indicate that a safety-constrained tool can isolate valves without overloading their stems in most "
        "interventions and without threatening the firefighting reserve of a healthy network, but that degraded pumping, an unknown reserve and unverified stem condition each convert the "
        "intervention into a hidden impairment of a barrier. A conditional deployment rule that requires a known reserve and verified equipment condition removed these impairments in the simulations "
        "at the cost of fewer isolations. The framework, joint outcome events, an independent model of the shared protective system, scenarios in which demands are correlated, an outer loop over "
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
         "(release v3.0.0, MIT license) and archived at https://doi.org/10.5281/zenodo.23969346; running psp_study.py after HydraTorque_MC.py regenerates every number of this article."))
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
             "preliminary mechanical loads. Sections, figures and tables are numbered A2 to A7; Tables S1 to S11 and Figures S1 and S2 follow. These results use the tool model's own supply "
             "representation (a mix of firewater ring, fire truck and municipal hydrant sources); the network scenarios of the main text are documented in Part B."))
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
    for b in jbs_si:
        if b[0] in ("title", "author", "small", "blank"):
            continue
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
            rows.append([s, k.split(" (")[0], p1(j["S"]["p"], 1), p1(j["T"]["p"], 2), p1(j["F"]["p"], 2), p1(j["D"]["p"], 2), p1(j["acceptable"]["p"], 1), p1(j["acceptable_if_independent"], 1),
                         p1(j["impairment"]["p"], 2), p1(j["impairment_if_independent"], 2)])
    S_(("table", "Table S13. Joint outcomes for the three configurations in every scenario and with the simplified supply model of Part A: S, T, F, D, acceptable intervention (joint and as the product "
                 "of marginals), impairment (joint and product).",
         ["Scenario", "Configuration", "S", "T", "F", "D", "Acc.", "Acc. (product)", "Imp.", "Imp. (product)"], rows, [2.0, 1.6, 0.7, 0.7, 0.7, 0.7, 0.7, 0.8, 0.7, 0.8], 13))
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
            rows.append([s, k, p1(x["served"], 1), p1(x["acceptable"], 1), p1(x["impaired"], 2), p1(x["acceptable_given_deployed"], 1) if x["acceptable_given_deployed"] is not None else "–",
                         p1(x["impaired_given_deployed"], 2) if x["impaired_given_deployed"] is not None else "–"])
    S_(("table", "Table S16. Deployment rules by scenario.", ["Scenario", "Rule", "Served", "Acceptable", "Impaired", "Acc. | deployed", "Imp. | deployed"], rows, [2.4, 0.9, 0.8, 0.9, 0.9, 1.0, 1.0], 14))
