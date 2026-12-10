# -*- coding: utf-8 -*-
"""Author response letter for the Process Safety Progress major revision (PRS-26-00434, editor's decision of 8 Dec 2026).
    python build_response_psp.py  -> manuscript/HydraTorque_PSP_Response_to_Editor.docx   (word counts are read from the built manuscript)"""
import os
import re

import docx
from docx.shared import Pt, Inches

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")
ms = docx.Document(os.path.join(OUT, "HydraTorque_PSP_Manuscript.docx"))
paras = [p.text for p in ms.paragraphs]
txt = "\n".join(paras)
W = lambda s: len(re.findall(r"\S+", s))
tab_words = sum(W(c.text) for t in ms.tables for r in t.rows for c in r.cells)
i_ref = paras.index("References")
ref_words = W("\n".join(paras[i_ref:]))
total = W(txt) + tab_words
running = total - ref_words - tab_words
n_tab = len(re.findall(r"^Table \d+\. ", txt, re.M))
n_fig = len(re.findall(r"^Figure \d+\. ", txt, re.M))
si = docx.Document(os.path.join(OUT, "HydraTorque_PSP_Supplementary_Information.docx"))
si_t = [p.text for p in si.paragraphs]
n_si_tab = len([x for x in si_t if re.match(r"Table S\d+\. ", x)])
n_si_fig = len([x for x in si_t if re.match(r"Figure S\d+\. ", x)])
partc = [int(x) for x in re.findall(r"Tables S(\d+)–S(\d+)", txt[txt.index("Part C (Sections C1 to C4)"):])[0]]

d = docx.Document()
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in d.sections:
    s.left_margin = s.right_margin = Inches(1)


def P(t, b=False, it=False):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = b; r.italic = it
    return p


P("Response to the editor", b=True)
P("Manuscript PRS-26-00434: \"Risk-Informed Emergency Valve Isolation: Coupling Firewater Availability, Independent Verification and Human Reliability\"")
P("Leon Sandler, Independent Researcher, Northbrook, Illinois, USA (sandler.leon@gmail.com)")
P("Dear Mr. Ness,")
P("Thank you for the decision and for the clear guidance. The manuscript has been revised as requested: it is now well under the 7,000-word limit, the methodology has been "
  "moved to the supplement, the introduction has been shortened, and a new section states what the work offers practitioners. No result has been removed or changed; material "
  "that was condensed in the main text is reproduced in full in a new Part C of the Supplementary Information. My responses follow.")

P("1. Length (limit 7,000 words)", b=True)
P("Editor: \"Process Safety Progress has a limit of 7000 words … we desire that you revise your manuscript to under 7000 words. Consider removing less consequential material, moving "
  "methodology into a supplement, and shortening background (the introduction).\"", it=True)
P("Response. The revised manuscript has %s words in total, counting everything in the file: title, abstract, all text, figure and table captions, table contents, declarations "
  "and the reference list. Without the references and table contents, the running text is %s words. The submitted version had about 9,400 words on the same basis. The changes:" % (f"{total:,}", f"{running:,}"))
for t in [
    "Introduction shortened from five paragraphs (641 words) to two (269 words). It now opens with the problem and the practical question the paper answers.",
    "Methodology moved to the supplement. Section 4 (about 540 words, previously about 1,550) now summarizes the model, the scenarios, the verification architectures and "
    "the verification-delay boundary, Eq. (3). The full methodology is reproduced word for word in Supplementary Sections C2 (tool and valve model, firewater network, valve condition "
    "and setting errors, uncertainty treatment, verification, timing, consequences and common causes) and C3 (model verification).",
    "Secondary results moved to Supplementary Section C4: the error of assuming independent barriers, the setting-error and derating details, the parameter-uncertainty details, the "
    "network sensitivity study, the rules under imperfect verification, the coverage trade-off, and the general discussion and validation planning. The main text keeps one or two "
    "sentences on each, with the supplementary location.",
    "Six tables moved to the supplement: the comparison of alternative means of operating a seized valve, the verification architectures, valve condition and setting errors, rules "
    "under imperfect verification, the zero-failure demonstration plan, and the testable predictions (now Supplementary Tables S%d–S%d)." % tuple(partc),
    "The main text now has %d figures and %d tables, all cited in numerical order. The Supplementary Information has %d figures and %d tables, all numbered in order of appearance "
    "and all cited in the main text." % (n_fig, n_tab, n_si_fig, n_si_tab),
]:
    d.add_paragraph(t, style="List Bullet")

P("2. Value for practitioners", b=True)
P("Editor: \"Our key readers are working in industry, trying to make process safety safer, and have time constraints. How does your contribution assist them in this goal?\"", it=True)
P("Response. The paper now addresses this directly. The introduction states the practical question: under which conditions does drawing on firewater to close a valve reduce risk, and "
  "what must be known before it is deployed? The abstract ends with the three checks that follow. Section 6 gives a conditional deployment rule that a facility can use as a "
  "screening checklist in emergency planning (Figure 9). A new Section 7, \"Implications for process safety practice\", gives five practical points:")
for t in [
    "judge an intervention that draws on a protective system by how often it impairs another barrier, not only by how often it succeeds: the two tool configurations isolated valves "
    "at similar rates but differed by a factor of about twenty in barrier impairment;",
    "establish the state of the firewater system (pump status and concurrent demand) before connecting: in degraded networks the tool rarely created a deficiency but drew, unseen, on "
    "one that already existed;",
    "treat stem condition as safety information and set torque-limiting devices from a verified allowable torque, or derate them;",
    "do not equate a completed stroke with isolation: independent position and identity verification removed most false confirmations, but its time must be budgeted against the "
    "escalation window, and in short windows a slow check costs more than it gains;",
    "plan validation for clustered trials, with the number of trials and valves needed for a zero-failure demonstration.",
]:
    d.add_paragraph(t, style="List Bullet")
P("Section 7 also notes that the same joint assessment applies to other interventions that share resources with protective systems. Limitations (Section 8) are stated briefly; all "
  "inputs are assumed distributions and the results are concept-stage predictions to be tested.")

P("3. Other changes", b=True)
for t in [
    "The abstract (199 words) was revised to end with the practical checks.",
    "Supplementary tables and figures are numbered, placed and cited in sequential order. Each supplementary figure and table follows the paragraph that first cites it. "
    "In the main text, every individual citation of a supplementary item appears in ascending order, and an overview at the end of the Introduction lists the items of Parts A, "
    "B and C. All are labelled consistently as \"Supplementary Figure Sx\" and \"Supplementary Table Sx\". Part C (Sections C1 to C4) was added, and every supplementary item "
    "is cited in the main text.",
    "Eq. (3), the verification-delay boundary, is now described as an optimistic estimate within the modeled scenarios, not as an established general upper bound.",
    "The difference between Tables 4 and 5 is now explained. The verification and timing model behind Table 4 also allows a refused demand to be served anyway under workload "
    "(rule bypass). Re-evaluated without bypass, the same rules give the impairment and service levels of Table 5 (script psp_v32_bypass_check.py in the repository).",
    "The caption of Table 3 states that its binomial intervals reflect sampling uncertainty under independent draws, and points to the cluster-bootstrap intervals.",
    "The abstract states that the false-isolation figures apply to the derated rule over the modeled scenario mix. The validation sample size is given as an approximate "
    "design-effect calculation, with the number of complete 20-trial sets.",
    "The main-text figures (1 to %d) and tables (1 to %d) are cited in numerical order and are also provided as separate files, numbered in the same sequence." % (n_fig, n_tab),
    "The code and results are unchanged. The repository release v3.3.0 contains the revised manuscript; the data availability statement continues to cite the code release v3.2.1, "
    "which regenerates every number.",
]:
    d.add_paragraph(t, style="List Bullet")
P("Because the text was restructured rather than edited line by line, a marked-up comparison would show almost the whole manuscript as changed; the mapping above lists where "
  "each part of the previous version now appears. I would be glad to provide a tracked-changes version if it is required.")
P("Thank you for considering the revised manuscript.")
P("Sincerely,")
P("Leon Sandler")
fn = os.path.join(OUT, "HydraTorque_PSP_Response_to_Editor.docx")
d.save(fn)
print("saved", fn, "| total", total, "running", running, "tables", n_tab, "figures", n_fig, "SI", n_si_fig, n_si_tab, "Part C", partc)
