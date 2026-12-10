# -*- coding: utf-8 -*-
"""Separate Word files for the main-text tables (Wiley: "at revision, figures and tables should be provided as separate files").
Each file is the built manuscript reduced to one table and its caption, so the table keeps the manuscript's styles.
    python build_table_files.py  -> manuscript/tables/Table1.docx ... TableN.docx"""
import copy
import os
import re

import docx

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "HydraTorque_PSP_Manuscript.docx")
OUT = os.path.join(HERE, "..", "tables")
os.makedirs(OUT, exist_ok=True)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

base = docx.Document(SRC)
body = list(base.element.body.iterchildren())
tables = []
for i, el in enumerate(body):
    if el.tag == W + "tbl":
        cap = None
        for j in (i + 1, i - 1):                       # caption paragraph is next to the table
            if 0 <= j < len(body) and body[j].tag == W + "p":
                t = "".join(x.text or "" for x in body[j].iter(W + "t"))
                if re.match(r"Table \d+\. ", t):
                    cap = (j, t)
                    break
        assert cap, "no caption next to table %d" % i
        tables.append((int(re.match(r"Table (\d+)\.", cap[1]).group(1)), i, cap[0]))
assert [n for n, _, _ in tables] == list(range(1, len(tables) + 1)), tables
for n, ti, ci in tables:
    d = docx.Document(SRC)
    els = list(d.element.body.iterchildren())
    keep = {ti, ci}
    for k, el in enumerate(els):
        if k not in keep and not el.tag.endswith("sectPr"):
            d.element.body.remove(el)
    for ln in d.element.body.iter(W + "lnNumType"):      # no line numbers in a single-table file
        ln.getparent().remove(ln)
    d.save(os.path.join(OUT, "Table%d.docx" % n))
print("tables:", len(tables), "->", OUT)
