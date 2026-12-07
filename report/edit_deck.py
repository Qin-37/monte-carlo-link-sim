# -*- coding: utf-8 -*-
"""Revise slides 6, 12, 13, 14 and 20 of the Communication Lab deck."""
import copy
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from PIL import Image

BASE = r"E:\Must\2609\Communication Labarotory Project II\03_Report"
SRC = os.path.join(BASE, "Communication_Lab_Project_II_Presentation.pptx")
NEW = os.path.join(BASE, "Communication_Lab_Project_II_Presentation_revised.pptx")

BLUE = "3375BC"
NAVY = "142F5B"
INK = "212B36"
GREY = "5C6977"
PALE = "ECF2F9"
HAIR = "D3DDE9"
CODE_BG = "1E2A38"
CODE_FG = "DDE6EE"

FONT = "Calibri"


# ----------------------------------------------------------------- helpers
def rect(slide, x, y, w, h, fill, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line:
        sh.line.color.rgb = RGBColor.from_string(line)
        sh.line.width = Pt(0.75)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.word_wrap = False
    return sh


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tb, tf


def para(tf, first=False, space_after=0, space_before=0, line=0.95,
         align=PP_ALIGN.LEFT, hang=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = line
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    if hang is not None:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(hang))))
        pPr.set("indent", str(-int(Inches(hang))))
    return p


def run(p, text, size, color, bold=False, font=FONT):
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = font
    r.font.color.rgb = RGBColor.from_string(color)
    return r


def drop(slide, ids):
    for sh in list(slide.shapes):
        if sh.shape_id in ids:
            sh._element.getparent().remove(sh._element)


def bullet_block(slide, x, y, w, h, items, size=11.2, glyph=14,
                 space_after=5.0, hang=0.20):
    tb, tf = textbox(slide, x, y, w, h)
    for i, (lead, body) in enumerate(items):
        p = para(tf, first=(i == 0), space_after=space_after, hang=hang)
        run(p, "\u2022  ", glyph, BLUE, bold=True)
        run(p, lead, size, NAVY, bold=True)
        run(p, body, size, INK)
    return tb


def set_notes(slide, lines):
    tf = slide.notes_slide.notes_text_frame
    tf.text = ""
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = line
        r.font.size = Pt(13 if i == 0 else 11.5)
        r.font.bold = i == 0
        r.font.name = FONT


# ----------------------------------------------------------------- load
prs = Presentation(SRC)
slides = prs.slides


def find(name):
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip() == name:
                return s
    raise KeyError(name)


# ================================================================= slide 6
s6 = slides[5]
drop(s6, set(range(8, 19)))

# accent rule under the subtitle, as on the other content slides
rect(s6, 0.78, 1.28, 1.45, 0.06, BLUE)

# --- left: simplified rationale ------------------------------------------
tb, tf = textbox(s6, 0.78, 1.54, 4.45, 0.28)
p = para(tf, first=True)
run(p, "WHY NOT rand / randn?", 11.5, BLUE, bold=True)

bullet_block(s6, 0.78, 1.86, 4.45, 1.40, [
    ("Wrong object. ", "rand gives U(0,1), randn a real Gaussian; a fading gain is neither."),
    ("Hidden transform. ", "Built-ins return numbers, not the map from uniform to the target law."),
    ("Untestable. ", "Naming the transform lets KS check the CDF the link really uses."),
])

# --- left: the core code --------------------------------------------------
tb, tf = textbox(s6, 0.78, 3.30, 4.45, 0.24)
p = para(tf, first=True)
run(p, "CORE CODE  \u2014  TWO TRANSFORMS", 9.5, BLUE, bold=True)

rect(s6, 0.78, 3.56, 4.45, 1.34, CODE_BG)
tb, tf = textbox(s6, 0.94, 3.64, 4.15, 1.18)
COMMENT = "8FA9C4"
code = [
    ("% (1) Rayleigh, inverse CDF", COMMENT),
    ("u  = rand(N,1);", CODE_FG),
    ("r  = sqrt(-2*log(1-u));", CODE_FG),
    (" ", CODE_FG),
    ("% (2) Gaussian, Box-Muller", COMMENT),
    ("u  = rand(N,1);  v = rand(N,1);", CODE_FG),
    ("z  = sqrt(-2*log(u)).*cos(2*pi*v);", CODE_FG),
]
for i, (line, col) in enumerate(code):
    p = para(tf, first=(i == 0), line=0.98)
    run(p, line, 10.0, col, font="Consolas")

# --- right: two generator panels -----------------------------------------
HEAD_Y = 1.50
CHART_Y = 1.78
PANEL_W = 3.10
X1, X2 = 5.55, 9.20

for x, head in ((X1, "RAYLEIGH AMPLITUDE"),
                (X2, "GAUSSIAN SAMPLE")):
    tb, tf = textbox(s6, x, HEAD_Y, PANEL_W, 0.24)
    p = para(tf, first=True, align=PP_ALIGN.CENTER)
    run(p, head, 9.5, BLUE, bold=True)

img_ray = os.path.join(BASE, "ppt_figs", "fig_rng_ray.png")
img_gauss = os.path.join(BASE, "ppt_figs", "fig_rng_gauss.png")
chart_h = PANEL_W * 1070.0 / 1374.0
s6.shapes.add_picture(img_ray, Inches(X1), Inches(CHART_Y),
                      Inches(PANEL_W), Inches(chart_h))
s6.shapes.add_picture(img_gauss, Inches(X2), Inches(CHART_Y),
                      Inches(PANEL_W), Inches(chart_h))

chart_bottom = CHART_Y + chart_h          # ~4.19
for x in (X1, X2):
    rect(s6, x, chart_bottom + 0.10, PANEL_W, 0.012, HAIR)

EQ_W = 3.05
BAND_C = chart_bottom + 0.68              # vertical centre of the formula band
for x, img in ((X1, os.path.join(BASE, "eq_new", "eq_ray.png")),
               (X2, os.path.join(BASE, "eq_new", "eq_gauss.png"))):
    iw, ih = Image.open(img).size
    h = EQ_W * ih / float(iw)
    s6.shapes.add_picture(img, Inches(x + (PANEL_W - EQ_W) / 2.0),
                          Inches(BAND_C - h / 2.0), Inches(EQ_W), Inches(h))

# --- bottom takeaway ------------------------------------------------------
rect(s6, 0.78, 5.42, 11.77, 0.80, PALE)
rect(s6, 0.78, 5.42, 0.07, 0.80, BLUE)
tb, tf = textbox(s6, 1.06, 5.42, 11.20, 0.80, anchor=MSO_ANCHOR.MIDDLE)
p = para(tf, first=True, line=0.95)
run(p, "Uniform samples in, Rayleigh and Gaussian samples out \u2014 four lines of MATLAB. "
       "KS compares CDFs: D = 0.0020 / 0.0019 against a 5 % critical value of 0.0030, "
       "so every later curve rests on a validated source.", 12.0, NAVY)

set_notes(s6, [
    "[Slide 6 \u00b7 about 1 minute 40 seconds]",
    "",
    "Why spend time on random numbers? Because a BER curve is a statistical estimate. If the "
    "generator has the wrong distribution, the curve still looks smooth and plausible, but it is "
    "simply wrong. So the generators are validated before the link is used.",
    "The two built-in functions are the wrong objects. rand returns a uniform variable and randn "
    "returns a real Gaussian sample, while a Rayleigh fading gain is the magnitude of a complex "
    "Gaussian pair, and the noise is added later as a separate draw. Writing the transforms out "
    "also makes them testable, which the built-ins do not.",
    "For Rayleigh I use the inverse CDF: draw u uniform and take r equal to the square root of "
    "minus two log of one minus u. For the Gaussian noise I use Box\u2013Muller: z equals the square "
    "root of minus two log u, times cosine of two pi v. Both are one line of MATLAB, shown at the "
    "bottom left of this slide.",
    "The KS test then compares the empirical CDF with the target one. The measured distances are "
    "0.0020 for Rayleigh and 0.0019 for Gaussian, below the five-percent critical value of about "
    "0.0030 for two hundred thousand samples. Both generators pass, so the randomness behind every "
    "later curve is statistically sound.",
])

# =========================================================== slides 12-14
advantage = {
    11: ("ADVANTAGES & LIMITS", [
        ("Simplest detector. ", "One real axis, one threshold at zero."),
        ("Most power-efficient. ", "Lowest E_b/N_0 for a given BER."),
        ("Phase tolerant. ", "The natural choice at very low SNR."),
    ]),
    12: ("ADVANTAGES & LIMITS", [
        ("Two bits per symbol. ", "BPSK's per-bit power, twice the rate."),
        ("Independent I and Q. ", "The BPSK error formula carries over."),
        ("Gray mapping. ", "One symbol error becomes one bit error."),
    ]),
    13: ("ADVANTAGES & LIMITS", [
        ("Four bits per symbol. ", "QPSK's rate doubles in the same bandwidth."),
        ("Smaller minimum distance. ", "16 points share one energy budget."),
        ("Needs SNR margin. ", "Used only where the budget allows."),
    ]),
}
NOTE_TAIL = {
    11: ("The three short bullets under the code sum up the format itself: BPSK uses the simplest "
         "possible detector, it is the most power-efficient coherent scheme, and it tolerates phase "
         "error better than the others, which is why it survives at very low SNR."),
    12: ("The three short bullets under the code sum up the format itself: two bits per symbol at "
         "BPSK's per-bit power, independent I and Q axes so the BPSK error formula carries over, "
         "and a Gray mapping that turns one symbol error into one bit error."),
    13: ("The three short bullets under the code sum up the format itself: four bits per symbol, a "
         "smaller minimum distance because sixteen points share one energy budget, and therefore "
         "an SNR margin that limits it to well-conditioned links."),
}
for idx, (label, items) in advantage.items():
    sl = slides[idx]
    tb, tf = textbox(sl, 0.78, 3.88, 5.35, 0.24)
    p = para(tf, first=True)
    run(p, label, 9.5, BLUE, bold=True)
    bullet_block(sl, 0.78, 4.12, 5.35, 1.02, items, size=10.8, glyph=12,
                 space_after=4.0, hang=0.18)
    # extend the existing speaker notes with the new block
    ntf = sl.notes_slide.notes_text_frame
    p = ntf.add_paragraph()
    r = p.add_run()
    r.text = NOTE_TAIL[idx]
    r.font.size = Pt(11.5)
    r.font.name = FONT

# ================================================================= slide 20
s20 = slides[19]
drop(s20, set(range(9, 25)))

# subtitle
for sh in s20.shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "Three Formats, Three Clear Trade-offs":
        sh.text_frame.paragraphs[0].runs[0].text = "What the Link Teaches"

tb, tf = textbox(s20, 0.78, 1.72, 11.70, 2.05)
items = [
    ("Rate costs power. ", "Every extra bit per symbol is paid for in SNR; no constellation escapes the exchange."),
    ("Trust nothing untested. ", "A BER curve is only as honest as the random source behind it, so the source is checked first."),
    ("Diversity buys reliability. ", "Independent branches make a fragile link dependable \u2014 many channels beat one."),
    ("One chain explains them all. ", "Source, mapper, channel, detector: only the constellation and the channel change."),
]
for i, (lead, body) in enumerate(items):
    p = para(tf, first=(i == 0), space_after=9.0, hang=0.24)
    run(p, "\u2022  ", 16, BLUE, bold=True)
    run(p, lead, 15.5, NAVY, bold=True)
    run(p, body, 15.5, INK)

cards = [
    ("Rate \u2194 Power", "every bit per symbol is paid in SNR"),
    ("Validate first", "a curve is only as good as its source"),
    ("Many beats one", "independent branches make a link reliable"),
]
for (cx, title, sub) in zip((0.78, 4.80, 8.83), [c[0] for c in cards],
                            [c[1] for c in cards]):
    rect(s20, cx, 3.75, 3.72, 1.45, PALE)
    rect(s20, cx, 3.75, 0.06, 1.45, BLUE)
    tb, tf = textbox(s20, cx + 0.22, 3.93, 3.30, 0.50)
    p = para(tf, first=True)
    run(p, title, 24, BLUE, bold=True)
    tb, tf = textbox(s20, cx + 0.22, 4.42, 3.26, 0.62)
    p = para(tf, first=True, line=0.95)
    run(p, sub, 12.5, GREY)

rect(s20, 0.78, 5.95, 11.77, 0.72, PALE)
rect(s20, 0.78, 5.95, 0.07, 0.72, BLUE)
tb, tf = textbox(s20, 1.06, 5.95, 11.20, 0.72, anchor=MSO_ANCHOR.MIDDLE)
p = para(tf, first=True, line=0.95)
run(p, "In one sentence: the constellation sets the rate, the channel sets the penalty, "
       "and diversity sets the reliability.", 13.5, NAVY)

set_notes(s20, [
    "[Slide 20 \u00b7 about 1 minute]",
    "",
    "Let me close with what the numbers mean rather than the numbers themselves.",
    "First, rate and power are one budget. Every extra bit that a constellation carries has to be "
    "paid for with SNR, and no format escapes that exchange; the three curves are the same trade seen "
    "at three points.",
    "Second, a result is only as trustworthy as the randomness behind it. The generators were built "
    "in the open and tested against their own distributions before a single BER point was computed, "
    "which is why the markers can be compared with the theory at all.",
    "Third, and most important, diversity is the most powerful idea in the deck. One channel can fall "
    "into a deep fade and take the link with it; several independent channels rarely fall together, "
    "so combining them makes the link dependable rather than merely stronger. Many channels are more "
    "reliable than one, and that statement holds whatever the modulation.",
    "And underneath all of it is a single chain \u2014 source, mapper, channel, detector. Only the "
    "constellation and the channel model change, which is why one small simulator covers three formats, "
    "two channels and any number of branches.",
])

prs.save(NEW)
print("saved", NEW)
