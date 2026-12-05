# HydraTorque: risk-informed emergency valve actuation using industrial firewater systems

Leon Sandler, Independent Researcher — sandler.leon@gmail.com — ORCID 0009-0007-4584-808X

Code, results and manuscript for *"Risk-Informed Emergency Valve Isolation: Coupling Firewater Availability, Independent Verification and Human Reliability,"* prepared for **Process Safety Progress** (Wiley / AIChE), release v3.2.1. Earlier releases (v2.x) hold the computational design study of the same tool, which is now Part A of the Supplementary Information.

## v3.2.0: verification, timing and consequences (`psp_v32.py`)

A completed stroke is not a confirmed isolation. `psp_v32.py` adds, on top of the tool and network models:

* **Independent verification and false isolation.** Five verification architectures (V0 operator judgement, V1 turn count, V2 stem-position sensor, V3 sensor and valve-identity check, V4 V3 plus process evidence). True isolation I = stroke completed on the correct valve, no coupling slip, seat sealing; false isolation = not I but a positive indication. False isolation: V0 16.4%, V1 4.1%, V2 3.0%, V3 1.9%, V4 0.66% (assumed error rates).
* **Time to confirmed isolation.** Response, deployment, actuation, verification and recovery against a time to escalation H; closed-form verification-delay boundary d* (Eq. 4 of the manuscript), which matches the simplified simulation within about 0.05 min; in the full model the tolerable delay for V3 over V0 is none, 0.5, 3.5 and 9.8 min for H = 15, 20, 30 and 45 min.
* **Consequence event tree** with dimensionless losses, a shared-severity (Gaussian copula) common-cause model, bypass of the deployment rule, risk-benefit maps over H and the reliability of the alternative means, and pilot acceptance criteria with a Kish design effect (299 independent trials, or 868 with 20 trials per valve and intra-valve correlation 0.1, to bound false isolation below 1%).
* Hypotheses stated before the runs: H1 and H2 supported; H3 (common cause changes the decision) and H4 (bypass erodes most of the benefit) **not supported** within the modelled ranges.

v3.1 additions in `psp_study.py`: decomposition of firewater outcomes into pre-existing deficiency and tool-induced deficiency (pressure loss at protected nodes), network-realization cluster intervals, zero-event upper bounds (draw-level and cluster-level), a verification-error sweep (5-30%) of the deployment rule and a network sensitivity study (main diameter, design flow, required pressure, ring length, one or two pumps).

Reproduce: `python psp_study.py` (about 8 minutes), `python psp_v32.py` (about 13 minutes; writes results/psp_v32.json and figures/PSP_verification.png, PSP_crossover.png, PSP_phase.png), `python psp_figures.py`, then the manuscript builders below.

## v3.0.0: process-safety study (`psp_study.py`)

The firewater-powered valve operator draws on a protective system (firewater) to restore another (isolation), and can overload the stem it acts on. `psp_study.py` evaluates stroke completion S, stem over-torque T, stem damage D and firefighting-reserve violation F **jointly on the same draws**: acceptable intervention = S and not (T, F, D), barrier impairment = T or F or D. An independently implemented firewater-ring model (global gradient algorithm, the method of EPANET; checked against an analytic case) benchmarks the flow-test supply curve of the tool model (median largest deviation 1.2%) and generates five emergency scenarios with concurrent firefighting demand.

| Scenario | Acceptable, baseline / constrained | Impairment, baseline / constrained |
|---|---|---|
| A normal standby | 66.1% / 65.1% | 15.8% / 0.8% |
| B moderate firefighting | 65.8% / 64.6% | 15.9% / 0.8% |
| C major process fire | 65.5% / 64.8% | 16.0% / 0.9% |
| D degraded pumping | 2.4% / 2.8% | 95.4% / 0.6% |
| E degraded pumping, reserve unknown | 2.9% / 2.5% | 94.8% / 94.2% |
| simplified supply model (earlier study) | 62.4% / 62.5% | 15.6% / 0.7% |

Unverified stem degradation raised over-torque of the constrained tool to 3.7% (verified: 0.00%); over 150 assumption sets its over-torque ranged 0.12% to 3.7% (5th to 95th percentile); a conditional deployment rule (known reserve, verified stem) served 48.2% of demands with 0.00% impairment, against 10.9% impairment when always deploying. All inputs are assumed distributions; results are concept-stage simulations, not measurements.

Reproduce: `python psp_study.py` (about 5 minutes; writes results/psp.json and figures/PSP_*.png), `python psp_figures.py`, then `python manuscript/src/build_psp.py` and `python manuscript/src/build_cover_letter_psp.py`. Tests: `python -m pytest tests` (38).

## Earlier releases: tool model and design study (v2.x)

A portable water-hydraulic operator (motor displacement D, planetary ratio R, torque-limiting relief valve, flow limiter) is driven through a fire hose from existing firewater infrastructure. `HydraTorque_MC.py` (numpy and matplotlib only) is a Monte Carlo model with an explicit hydraulic circuit, motor leakage and start-up efficiency, a relief valve and the **pressure surge on stall**, evaluated on 200,000 draws. Each added mechanism can be switched off; with all switched off the engine reproduces the concept-stage model (`legacy_v1/`, the Wazoku white-paper script) draw for draw.

**Every input distribution is an assumed prior for a concept-stage study (no measured data). All results are simulation outputs under those assumptions; the model is verified numerically, not validated physically.**

## Headline results (baseline tool: 200 cc, 250:1, 60 gpm, relief at 2 x median breakaway; valve-class mix)

| Quantity | Concept-stage model (v1) | Model 2 |
|---|---|---|
| Stroke completed within 15 min | 80.0% | 75.3% |
| Stroke completed without exceeding the allowable stem torque ("safe stroke") | 75.3% (not reported in v1) | 62.6% |
| Over-torque probability | 5.5% | 15.2% |
| Stem-damage probability | 0.1% | 1.1% |
| Water per successful stroke (median) | "50–100 L/min" | 1,601 L (60 gpm limiter; the 13–26 gpm of v1 is the flow at 1–2 rpm, too slow for a 15-minute stroke) |

Under a 1% limit on the over-torque probability (an illustrative constraint) the best design of each family holds out of sample (1.0% and 1.0% over-torque) at a safe-stroke probability of 53.8% (no accumulator) and 59.9% (hose-side accumulator absorbing 75% of the surge), against 62.6% for the baseline. The optimum survives wrong priors for valve torque, supply, seizure, efficiency and fouling, but **not** a stem 30% weaker than its data sheet (13% over-torque) or a surge twice the prior.

**Creep (v2.1.0).** An adjustable flow limiter that runs slowly for the first turn and the last two turns of the stroke lowers the flow that the stall has to stop, and with it the surge: on the baseline tool two turns at 20 gpm lower the over-torque probability from 15.2% to 8.9% and raise the safe-stroke probability from 62.7% to 67.6% at a cost of about 0.8 min of stroking time. Under the 1% over-torque limit, allowing creep raises the best safe-stroke probability from 53.8% to 59.5% (no accumulator) and from 59.9% to 63.7% (accumulator).

## Surge model check, stem strength, confidence limits and mechanical loads (v2.2.0)

* **Transient check** (`study_moc`): the surge relations of the model reproduce the classical Joukowsky and Michaud results exactly against a method-of-characteristics simulation of the hose, and the model's peak pressure is at or above the simulated peak in 97% of 300 random cases (median ratio 1.19); the prior of the unrelieved fraction holds only for relief valves that respond within about 0.1 s. This verifies the screening model against its own physics; it is **not** an experimental validation.
* **Stem strength** (`study_stem`): the optimized design (accumulator and creep) has 0.98% over-torque at the data-sheet stem strength, 2.4% with stems 10% weaker and 14% with stems 30% weaker; holding 1% at a 30% uncertainty needs a relief chart lowered to 0.36 of the allowable stem torque and leaves 38% safe strokes. The design is not operationally safe without verified stem strengths.
* **Confidence limits** (`study_ci`): Wilson 95% limits of the over-torque probability on 200,000 independent draws (upper limits up to 1.03% for designs chosen at an estimated 1%) and a strict rule that admits a design only if the upper limit of its in-sample estimate is at most 1%.
* **Mechanical loads** (`study_mech`): peak stall torque up to 4,982 N.m (99th percentile, baseline), gearbox rating 5,717 to 8,543 N.m, reaction force 5.6 to 8.3 kN at a 0.6 m arm, accumulator gas volume of a few litres; screening estimates, not a design.

Run them without repeating the main study: `python HydraTorque_MC.py --extras --outdir results`.

## Quick start

```
pip install -r requirements.txt
python HydraTorque_MC.py --demo                          # verification suite (about 1 minute)
python -m pytest -q tests                                # 31 automated checks
python HydraTorque_MC.py --reproduce --outdir results    # every result of the paper (about 10 minutes, seed 2026)
python make_figures.py                                   # figures 1-13 and S1-S2 from results/results.json
python manuscript/src/build_manuscript.py                # manuscript + Supplementary Information (needs python-docx)
python HydraTorque_MC.py --legacy --outdir legacy_out    # the concept-stage study, unchanged
```

## Verification

Draw-for-draw equivalence with the concept-stage model when the six added mechanisms are off; closed-form breakaway probability (max deviation 0.0024); closed-form over-torque probability of a relief-limited tool; mechanical output power never above the hydraulic power at the motor (max ratio 0.791) and tap power never below motor power; unit, hose-friction and Joukowsky checks; monotonicity in supply pressure, accumulator fraction and relief setting; adaptive reserve rule removes reserve violations; common-random-number reproducibility. These check the model against its own assumptions; they do not validate the assumptions.

## Contents

| Path | Contents |
|---|---|
| `HydraTorque_MC.py` | the model, studies and optimization (numpy + matplotlib) |
| `tests/` | pytest checks |
| `results/results.json` | all results of the paper (seed 2026) |
| `figures/` | figures 1–13 and S1–S2 |
| `manuscript/` | manuscript, Supplementary Information, cover letter (docx + pdf), ChemRxiv copy, builders in `manuscript/src` |
| `legacy_v1/` | the concept-stage script and its results (unchanged) |

## Versions

* **v3.2.1** (2026-12-05) — data availability statement names psp_v32.py among the scripts that regenerate the results; release number updated in the manuscript and cover letter. No change to code or results.
* **v3.2.0** (2026-12-05) — Process Safety Progress manuscript revised and retitled ("Risk-Informed Emergency Valve Isolation: Coupling Firewater Availability, Independent Verification and Human Reliability"): `psp_v32.py` (verification architectures, false isolation, time to confirmed isolation, analytical verification-delay boundary, consequence event tree, common cause, rule bypass, risk-benefit maps, pilot criteria, hypotheses H1-H4), firewater-outcome decomposition, cluster intervals and zero-event bounds, verification-error sweep, network sensitivity (`psp_study.py`, version 3.1.0); standards cited by edition; 38 tests. `HydraTorque_MC.py` unchanged.
* **v3.0.0** (2026-12-05) — repositioned for Process Safety Progress: joint barrier events, firewater-ring model (global gradient algorithm), scenarios A-E, verified and unverified stem condition, relief-setting errors, outer loop over assumptions, conditional deployment rule; the design study became SI Part A; 36 tests.

* **v2.3.2** (2026-11-06; Zenodo paper v6 10.5281/zenodo.24020481, code 10.5281/zenodo.24020484) — corresponding-author email in the manuscript, supplement, cover letter and ChemRxiv copy changed to the address registered in the submission system (sandler.leon@gmail.com); no change to code or results.
* **v2.3.1** (2026-11-05; Zenodo paper v5 10.5281/zenodo.23994379, code 10.5281/zenodo.23994380) — language edit of the manuscript merged hunk by hunk (American spelling, commas, articles and plain wording accepted; 18 paragraphs and about 50 hunks that changed meaning, broke a name or a term, or introduced a typo rejected; equations, figures, tables and references unchanged; `manuscript/src/merge_rubriq_ht.py`, `manuscript/src/rubriq_merge_report_v2.3.1.txt`). No change to code or results. The manuscript docx is the merged file; `build_manuscript.py` regenerates the text before the edit.
* **v2.3.0** (2026-11-05; Zenodo paper v4 10.5281/zenodo.23994264, code 10.5281/zenodo.23994265) — the motor speed at the flow limit (3,000 rpm, an assumed requirement) is part of the design search (`RPM_CAP`, `motor_rpm`, `best_feasible` respects it, `best_any` does not); the recommended configuration is the speed-constrained design (D = 473 cc, R = 109, 534 rpm); accumulator volumes in the manuscript are labeled as required gas volumes (hypothetical for designs without an accumulator); a fresh clone reproduced all results; 31 tests.
* **v2.2.0** (2026-11-05; Zenodo paper v3 10.5281/zenodo.23993401, code 10.5281/zenodo.23993408) — response to a submission-readiness review: method-of-characteristics check of the surge model (`moc_peak`, `study_moc`), stem-strength study with derating (`study_stem`), Wilson limits and strict compliance rule (`study_ci`), preliminary mechanical loads (`study_mech`), `--extras`; five new tests (30 in total); manuscript shortened and restructured (figures 1-15, tables 1-10).
* **v2.1.0** (2026-11-05; Zenodo paper v2 10.5281/zenodo.23992903, code 10.5281/zenodo.23992904) — creep at the start and at the end of travel (`Tool2.creep_*`, `study_creep`, six-variable design search, 5 new tests); eight design families; figures and tables of the manuscript numbered in order of citation; `HydraTorque_MC.py` version 2.1.0.
* **v2.0.0** (2026-11-04) — model 2: surge on stall, motor leakage, start-up efficiency, source characteristic, exhaust back-pressure; safe-stroke criterion; firefighting-reserve model with adaptive rule; safety-constrained multi-objective optimization with out-of-sample, robustness and chart-basis studies; benchmarks; water-budget reconciliation. Corrects two statements of the concept-stage white paper (see above).

## Archive and citation

Software (all versions): https://doi.org/10.5281/zenodo.23969346 · Manuscript (all versions): https://doi.org/10.5281/zenodo.23969344.

Code is MIT-licensed (`LICENSE`); the manuscript is CC BY 4.0. Tested with Python 3.11, numpy 2.4.6, matplotlib 3.11.1.
