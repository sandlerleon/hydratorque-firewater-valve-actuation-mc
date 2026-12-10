# -*- coding: utf-8 -*-
"""Check behind the difference between the verification/timing model (Table 4 of the PSP manuscript) and the deployment-rule evaluation (Table 5):
the same strict and derated rules evaluated in psp_v32 with and without rule bypass under workload (refused demands served anyway).
    python psp_v32_bypass_check.py  -> results/psp_v32_bypass_check.json   (about 80 s)"""
import json
import os

import psp_v32 as V

if __name__ == "__main__":
    phys = V.physical(n=60_000)
    out = {}
    for pol in ("strict", "derated"):
        for byp in (V.PAR["p_bypass"], 0.0):
            par = dict(V.PAR); par["p_bypass"] = byp
            m = V.mix(phys, pol, "V0", par, seed=100)
            out["%s bypass=%.2f" % (pol, byp)] = dict(served=round(m["served"], 4), imp=round(m["imp"], 5))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "psp_v32_bypass_check.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(out, indent=1))
