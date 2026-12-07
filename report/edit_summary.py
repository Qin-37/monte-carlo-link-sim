# -*- coding: utf-8 -*-
"""Rebuild the summary slide (20) of the Communication Lab deck in a simpler form."""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

BASE = r"E:\Must\2609\Communication Labarotory Project II\03_Report"
SRC = BASE + r"\Communication_Lab_Project_II_Presentation_v2.pptx"
OUT = BASE + r"\Communication_Lab_Project_II_Presentation.pptx"

BLUE, NAVY, GREY, PALE = "3375BC", "142F5B", "5C6977", "ECF2F9"
FONT = "Calibri"


def rect(slide, x, y, w, h, fill):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    return tf


def para(tf, first=False, space_after=0, line=0.95, align=PP_ALIGN.LEFT):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = line
    p.space_after = Pt(space_after)
    return p


def run(p, text, size, color, bold=False):
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = RGBColor.from_string(color)
    return r


prs = Presentation(SRC)
slide = prs.slides[19]

# --- clear everything between the header rule and the footer -------------
for sh in list(slide.shapes):
    top = sh.top / 914400.0 if sh.top is not None else -1
    if 1.5 <= top <= 6.9:
        sh._element.getparent().remove(sh._element)

# subtitle
for sh in slide.shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "What the Link Teaches":
        sh.text_frame.paragraphs[0].runs[0].text = "Three Simple Conclusions"

CARDS = [
    ("More branches,\nbetter link.", "diversity makes a fading channel dependable"),
    ("Higher order,\nhigher rate, more power.", "every extra bit is paid for in SNR"),
    ("Tested source,\ntrusted curve.", "the randomness is validated before the link"),
]

TOP, H, W = 1.95, 2.45, 3.72
for x, (head, sub) in zip((0.78, 4.80, 8.83), CARDS):
    rect(slide, x, TOP, W, H, PALE)
    rect(slide, x, TOP, 0.06, H, BLUE)
    tf = textbox(slide, x + 0.26, TOP, W - 0.52, H, anchor=MSO_ANCHOR.MIDDLE)
    p = para(tf, first=True, space_after=10, line=1.0)
    run(p, head, 21, BLUE, bold=True)
    p = para(tf, line=1.0)
    run(p, sub, 11.5, GREY)

rect(slide, 0.78, 5.35, 11.77, 0.72, PALE)
rect(slide, 0.78, 5.35, 0.07, 0.72, BLUE)
tf = textbox(slide, 1.06, 5.35, 11.20, 0.72, anchor=MSO_ANCHOR.MIDDLE)
p = para(tf, first=True, line=0.95)
run(p, "In short: more branches beat one, and every extra bit costs power.", 13.5, NAVY)

# --- speaker notes --------------------------------------------------------
tf = slide.notes_slide.notes_text_frame
tf.text = ""
lines = [
    ("[Slide 20 \u00b7 about 1 minute]", True),
    ("", False),
    ("Let me close with three simple conclusions rather than three numbers.", False),
    ("First, more branches are better. When one channel fades, the others keep the link alive, so "
     "diversity is the cheapest way to make a fading link dependable.", False),
    ("Second, higher order gives more bits but needs more power. Every extra bit has to be paid for "
     "in SNR, and no format escapes that exchange.", False),
    ("Third, a tested source makes a trustworthy curve. The randomness was validated before the link "
     "ran, which is why the markers can be compared with the theory.", False),
    ("And underneath all of it there is one chain: source, mapper, channel, detector. Only the "
     "constellation and the channel change.", False),
]
for i, (text, bold) in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run()
    r.text = text
    r.font.size = Pt(13 if i == 0 else 11.5)
    r.font.bold = bold
    r.font.name = FONT

prs.save(OUT)
print("saved", OUT)
