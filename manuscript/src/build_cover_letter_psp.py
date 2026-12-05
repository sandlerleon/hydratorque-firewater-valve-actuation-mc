# -*- coding: utf-8 -*-
"""Cover letter for Process Safety Progress (numbers from results/psp.json and results/results.json).
    python build_cover_letter_psp.py   -> manuscript/HydraTorque_PSP_Cover_Letter.docx"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from docx.shared import Inches, Pt

from common import OUT, pc
import psp_content as PC

SC = PC.SC
A_, E_ = SC["A normal standby"], SC["E degraded pumping, reserve unknown"]
d = Document()
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5); st.paragraph_format.space_after = Pt(5)
for s in d.sections:
    s.left_margin = s.right_margin = Inches(0.85); s.top_margin = s.bottom_margin = Inches(0.6)


def para(t, bold=False, after=None):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = bold
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


para("Leon Sandler", True, 0)
for t in ("Independent Researcher, Northbrook, Illinois, USA", "sandler.leon@gmail.com", "ORCID 0009-0007-4584-808X"):
    para(t, after=0)
para("5 December 2026")
para("The Editor", after=0); para("Process Safety Progress", after=10)
para("Submission of a research article: “%s”" % PC.TITLE_PSP, True)
para("Dear Editor,")
para("I submit the enclosed manuscript for consideration in Process Safety Progress. It addresses a question that arises whenever an emergency intervention draws on an existing protective "
     "system: does restoring one barrier impair another? The case studied is the closing of stiff or seized process valves during a loss of power or instrument air with a portable "
     "operator driven by the plant's firewater, which shares its water with firefighting and can overload the valve stem it acts on.")
para("The manuscript contributes a probabilistic assessment framework rather than a device design. Stroke completion, stem over-torque and firefighting-reserve violation are evaluated "
     "jointly on the same Monte Carlo draws; an independently implemented hydraulic model of a firewater ring generates five emergency scenarios in which firefighting demand and the need "
     "for isolation occur together; verified and unverified valve condition, relief-setting errors and an outer loop over the input assumptions are included; and the results are turned "
     "into a conditional deployment rule. Under assumed inputs, a safety-constrained configuration reduced stem over-torque from %s to %s, and a healthy firewater ring absorbed the tool's "
     "withdrawal even during a major fire. With degraded pumping the network was usually unable to meet its protected fire demand before the tool was connected; with the reserve "
     "unknown, tool withdrawal exceeded the available reserve in %s of interventions while adding a median of %s psi of pressure loss, so the tool mostly drew on a barrier that was "
     "already failing, and the manuscript separates these outcomes. A rule requiring a known reserve and verified stem condition produced no observed impairment under the sampled "
     "conditions, at reduced isolation coverage; upper confidence bounds and the effect of imperfect verification are reported."
     % (pc(A_[PC.BASE_K]["T"]["p"], 0), pc(A_[PC.REC_K]["T"]["p"], 1), pc(E_[PC.REC_K]["F"]["p"], 0), "%.1f" % E_[PC.REC_K]["dP_median_psi"]))
para("The framework also distinguishes a completed stroke from a confirmed, timely isolation. Five verification architectures are compared: operator judgement confirmed isolation "
     "falsely in %s of demands, and independent position and identity verification reduced this to %s. A closed-form boundary is derived for the verification delay beyond which "
     "additional information no longer improves timely isolation; it matches simplified simulations, while the full model shows that the tolerable delay is much shorter in short "
     "escalation windows. A consequence event tree, common-cause coupling, risk-benefit maps and statistically defensible criteria for a future pilot complete the analysis, and "
     "two of four hypotheses stated in advance were not supported and are reported as such." % (pc(PC.AR["V0"]["FI"], 1), pc(PC.AR["V3"]["FI"], 1)))
para("The study is computational and concept-stage: all inputs are stated assumptions and the device has not been built. Code, input "
     "distributions, seeds and result files are openly available (GitHub release v3.2.1, archived on Zenodo) and regenerate every number. The manuscript is original, is not under "
     "consideration elsewhere, and I am its sole author. I have no conflicts of interest and received no funding. A generative AI tool (Claude, Anthropic) assisted with code, figures "
     "and language editing (disclosed in the manuscript); I take full responsibility for the content.")
para("Thank you for considering this submission.")
para("Sincerely,")
para("Leon Sandler", True)
out = os.path.join(OUT, "HydraTorque_PSP_Cover_Letter.docx")
d.save(out)
print("saved", out)
