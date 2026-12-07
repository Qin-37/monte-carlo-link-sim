# -*- coding: utf-8 -*-
"""Turn underscore notation (N_r, E_b/N_0, h_i, f_R ...) into true subscripts."""
import io
import re
import sys
from copy import deepcopy

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from pptx import Presentation
from pptx.oxml.ns import qn

DECK = (r"E:\Must\2609\Communication Labarotory Project II\03_Report"
        r"\Communication_Lab_Project_II_Presentation_revised.pptx")
OUT = (r"E:\Must\2609\Communication Labarotory Project II\03_Report"
       r"\Communication_Lab_Project_II_Presentation_v2.pptx")

# a latin/greek letter, optional combining marks, then _ and ONE alphanumeric
SUB = re.compile(r"((?:[A-Za-z]|[\u0370-\u03ff])(?:[\u0300-\u036f])*)_([A-Za-z0-9])")
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
BASELINE = "-25000"

prs = Presentation(DECK)


def segments(text):
    """Split text into [(chunk, is_subscript), ...]."""
    out, pos = [], 0
    for m in SUB.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False))
        out.append((m.group(1), False))
        out.append((m.group(2), True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False))
    return out


def convert(run):
    r_el = run._r
    parent = r_el.getparent()
    idx = list(parent).index(r_el)
    for k, (chunk, is_sub) in enumerate(segments(run.text)):
        new = deepcopy(r_el)
        t = new.find(qn("a:t"))
        t.text = chunk
        t.set(XML_SPACE, "preserve")
        rPr = new.find(qn("a:rPr"))
        if rPr is None:
            rPr = new.makeelement(qn("a:rPr"), {})
            new.insert(0, rPr)
        if is_sub:
            rPr.set("baseline", BASELINE)
        else:
            rPr.attrib.pop("baseline", None)
        parent.insert(idx + k, new)
    parent.remove(r_el)


def walks(slide):
    for sh in slide.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    yield r
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    for para in cell.text_frame.paragraphs:
                        for r in para.runs:
                            yield r


changed = 0
for i, slide in enumerate(prs.slides, 1):
    for r in list(walks(slide)):
        name = (r.font.name or "")
        if "Consolas" in name:           # MATLAB code: underscores are part of the syntax
            continue
        txt = r.text
        if "Eb/N0" in txt:               # normalise the plain spelling first
            txt = txt.replace("Eb/N0", "E_b/N_0")
            r.text = txt
        if "_" not in txt or not SUB.search(txt):
            continue
        print(f"slide {i:>2}: {txt!r}")
        convert(r)
        changed += 1

prs.save(OUT)
print("runs converted:", changed)
