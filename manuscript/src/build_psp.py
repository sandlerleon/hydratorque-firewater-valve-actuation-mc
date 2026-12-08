# -*- coding: utf-8 -*-
"""Builds the Process Safety Progress manuscript and its Supplementary Information.
    python build_psp.py  -> manuscript/HydraTorque_PSP_Manuscript.docx, manuscript/HydraTorque_PSP_Supplementary_Information.docx"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docx_engine as E                                   # noqa: E402
import common                                             # noqa: E402
import content_front, content_a, content_b, content_c, content_d, content_si   # noqa: E402,F401  (fill common.B / common.BS: the technical study, reused in Part A of the SI)
from build_manuscript import build                        # noqa: E402
from psp_refs import PSP_LIB                              # noqa: E402
import psp_content as PC                                  # noqa: E402


def scan(blocks, cit):
    for b in blocks:
        for x in b[1:]:
            if isinstance(x, str):
                cit.scan(x)
            elif isinstance(x, list):
                for row in x:
                    for c in (row if isinstance(row, list) else [row]):
                        if isinstance(c, str):
                            cit.scan(c)


if __name__ == "__main__":
    PC.build_si(common.B, common.BS)
    PC.renumber_si()
    PC.PS.append(("refs",))
    cit = E.Citations(PSP_LIB)
    scan(PC.PB, cit)
    cit = E.Citations({k: PSP_LIB[k] for k in cit.order}); scan(PC.PB, cit)
    build(os.path.join(common.OUT, "HydraTorque_PSP_Manuscript.docx"), PC.PB, cit, journal=True)
    cit_si = E.Citations(PSP_LIB)
    scan(PC.PS, cit_si)
    cit_si = E.Citations({k: PSP_LIB[k] for k in cit_si.order}); scan(PC.PS, cit_si)
    build(os.path.join(common.OUT, "HydraTorque_PSP_Supplementary_Information.docx"), PC.PS, cit_si)
    print("built; main references:", len(cit.order), "SI references:", len(cit_si.order))
