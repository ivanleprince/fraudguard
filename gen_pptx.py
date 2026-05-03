# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from lxml import etree
import copy

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

# ── COLOURS ────────────────────────────────────────────────────────────────────
DARK_NAVY   = RGBColor(0x0A, 0x16, 0x28)
MID_NAVY    = RGBColor(0x1B, 0x3A, 0x6B)
TEAL        = RGBColor(0x00, 0xC9, 0xA7)
LIGHT_TEAL  = RGBColor(0xB2, 0xF0, 0xE8)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GREY  = RGBColor(0xF0, 0xF4, 0xF8)
GOLD        = RGBColor(0xFF, 0xC8, 0x00)
ACCENT_BLUE = RGBColor(0x4A, 0x9D, 0xFF)
DARK_TEXT   = RGBColor(0x0A, 0x16, 0x28)

# ── MORPH TRANSITION XML ────────────────────────────────────────────────────────
MORPH_XML = (
    '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'spd="slow" advClick="1"><p:morph originId="slideOrigin"/></p:transition>'
)
def add_morph(slide):
    tr = etree.fromstring(MORPH_XML)
    slide._element.insert(-1, tr)

# ── HELPERS ────────────────────────────────────────────────────────────────────
def blank_slide():
    blank_layout = prs.slide_layouts[6]
    return prs.slides.add_slide(blank_layout)

def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def bg_gradient(slide, c1=DARK_NAVY, c2=MID_NAVY):
    from pptx.oxml.ns import qn
    from lxml import etree
    bg_elem = slide.background._element
    bg_pr = bg_elem.find(qn('p:bgPr'))
    if bg_pr is None:
        bg_pr = etree.SubElement(bg_elem, qn('p:bgPr'))
    grad_fill = etree.SubElement(bg_pr, qn('a:gradFill'))
    gs_lst = etree.SubElement(grad_fill, qn('a:gsLst'))
    gs1 = etree.SubElement(gs_lst, qn('a:gs')); gs1.set('pos','0')
    srgb1 = etree.SubElement(gs1, qn('a:srgbClr'))
    srgb1.set('val', str(c1))
    gs2 = etree.SubElement(gs_lst, qn('a:gs')); gs2.set('pos','100000')
    srgb2 = etree.SubElement(gs2, qn('a:srgbClr'))
    srgb2.set('val', str(c2))
    lin = etree.SubElement(grad_fill, qn('a:lin'))
    lin.set('ang','5400000'); lin.set('scaled','0')

def box(slide, l, t, w, h, color, alpha=None):
    shp = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp

def txt(slide, text, l, t, w, h,
        size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
        italic=False, wrap=True):
    txb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.color.rgb = color
    run.font.italic = italic
    run.font.name  = 'Calibri'
    return txb

def txt_multi(slide, lines, l, t, w, h,
              size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
              spacing=1.15, first_bold=False):
    txb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txb.word_wrap = True
    tf = txb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        p.alignment = align
        p.space_after = Pt(4)
        run = p.add_run()
        run.text = line
        run.font.size  = Pt(size)
        run.font.bold  = bold or (first_bold and i == 0)
        run.font.color.rgb = color
        run.font.name  = 'Calibri'
    return txb

def accent_bar(slide, t=1.1, color=TEAL, w=0.07, h=0.45):
    shp = slide.shapes.add_shape(1, Inches(0.5), Inches(t), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = color
    shp.line.fill.background()

def divider(slide, t, color=TEAL, l=0.5, w=12.33, h=0.04):
    shp = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = color
    shp.line.fill.background()

def slide_header(slide, title, subtitle=None):
    bg_gradient(slide)
    box(slide, 0, 0, 13.33, 1.5, MID_NAVY)
    accent_bar(slide, 0.45)
    txt(slide, title, 0.72, 0.35, 11.5, 0.8, size=28, bold=True, color=WHITE)
    if subtitle:
        txt(slide, subtitle, 0.72, 1.05, 11.5, 0.45, size=14, color=LIGHT_TEAL, italic=True)
    divider(slide, 1.5)

def bullet_card(slide, l, t, w, h, title, items, title_color=TEAL,
                body_color=WHITE, bg_color=None, size=14, title_size=15):
    if bg_color:
        c = box(slide, l, t, w, h, bg_color)
    p2 = slide.shapes.add_textbox(Inches(l+0.15), Inches(t+0.1), Inches(w-0.3), Inches(0.4))
    tf = p2.text_frame
    r = tf.paragraphs[0].add_run()
    r.text = title; r.font.size = Pt(title_size)
    r.font.bold = True; r.font.color.rgb = title_color; r.font.name = 'Calibri'
    lines_box = slide.shapes.add_textbox(
        Inches(l+0.15), Inches(t+0.45), Inches(w-0.3), Inches(h-0.55))
    lines_box.word_wrap = True
    tf2 = lines_box.text_frame; tf2.word_wrap = True
    for i, item in enumerate(items):
        p3 = tf2.add_paragraph() if i > 0 else tf2.paragraphs[0]
        p3.space_after = Pt(3)
        r2 = p3.add_run()
        r2.text = item; r2.font.size = Pt(size)
        r2.font.color.rgb = body_color; r2.font.name = 'Calibri'

def num_badge(slide, number, l, t, size=0.5, color=TEAL):
    c = box(slide, l, t, size, size, color)
    txt(slide, str(number), l+0.04, t+0.04, size-0.08, size-0.08,
        size=16, bold=True, color=DARK_NAVY, align=PP_ALIGN.CENTER)

# =============================================================================
# SLIDE 1 — TITLE
# =============================================================================
s = blank_slide()
bg_gradient(s, DARK_NAVY, MID_NAVY)
box(s, 0, 0, 13.33, 7.5, DARK_NAVY)
# left teal bar
shp = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.18), Inches(7.5))
shp.fill.solid(); shp.fill.fore_color.rgb = TEAL; shp.line.fill.background()
# top accent line
shp2 = s.shapes.add_shape(1, Inches(0.18), Inches(1.8), Inches(12, ), Inches(0.06))
shp2.fill.solid(); shp2.fill.fore_color.rgb = TEAL; shp2.line.fill.background()
# bottom accent line
shp3 = s.shapes.add_shape(1, Inches(0.18), Inches(5.6), Inches(12), Inches(0.06))
shp3.fill.solid(); shp3.fill.fore_color.rgb = GOLD; shp3.line.fill.background()
# hospital icon box
icon_box = s.shapes.add_shape(1, Inches(10.2), Inches(2.2), Inches(2.6), Inches(2.6))
icon_box.fill.solid(); icon_box.fill.fore_color.rgb = MID_NAVY
icon_box.line.color.rgb = TEAL; icon_box.line.width = Pt(2)
txt(s, '+', 10.2, 2.2, 2.6, 2.6, size=80, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
# title text
txt(s, 'PATIENT LENGTH-OF-STAY', 0.5, 2.0, 9.5, 0.9,
    size=34, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
txt(s, 'PREDICTOR', 0.5, 2.75, 9.5, 0.9,
    size=34, bold=True, color=TEAL, align=PP_ALIGN.LEFT)
txt(s, 'A Machine Learning System for Predicting Hospital Admission Duration',
    0.5, 3.55, 9.5, 0.5, size=15, color=LIGHT_TEAL, italic=True)
txt(s, 'at Legacy Clinic, Kigali, Rwanda',
    0.5, 3.95, 9.5, 0.4, size=15, color=LIGHT_TEAL, italic=True)
divider(s, 5.65, color=GOLD, l=0.5, w=12.5, h=0.04)
txt(s, 'Presented by:  Uwera SOLANGE', 0.5, 5.75, 6.0, 0.4,
    size=13, bold=True, color=WHITE)
txt(s, 'Supervisor:  Mr. Jean De Dieu MWUNGURA', 0.5, 6.15, 7.0, 0.4,
    size=13, color=LIGHT_GREY)
txt(s, 'University of Kigali  |  BSc Information Technology  |  April 2026',
    0.5, 6.55, 9.5, 0.4, size=11, color=LIGHT_TEAL, italic=True)
txt(s, 'PROPOSAL DEFENCE', 10.3, 6.55, 2.7, 0.4,
    size=11, bold=True, color=GOLD, align=PP_ALIGN.RIGHT)
add_morph(s)

# =============================================================================
# SLIDE 2 — AGENDA
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, 'PRESENTATION OUTLINE', 'What we will cover today')
items = [
    ('01', 'Introduction & Background', TEAL),
    ('02', 'Statement of the Problem', ACCENT_BLUE),
    ('03', 'Research Objectives', TEAL),
    ('04', 'Research Questions', ACCENT_BLUE),
    ('05', 'Significance & Scope', TEAL),
    ('06', 'Literature Review Highlights', ACCENT_BLUE),
    ('07', 'Conceptual Framework', TEAL),
    ('08', 'Research Methodology', ACCENT_BLUE),
    ('09', 'Population & Sample Size', TEAL),
]
cols = [(0.4, 1.65), (4.7, 1.65), (9.0, 1.65),
        (0.4, 3.4),  (4.7, 3.4),  (9.0, 3.4),
        (0.4, 5.15), (4.7, 5.15), (9.0, 5.15)]
for (num, label, col), (lx, ty) in zip(items, cols):
    c = box(s, lx, ty, 4.0, 1.55, RGBColor(0x1B,0x3A,0x6B))
    shp_acc = s.shapes.add_shape(1, Inches(lx), Inches(ty), Inches(0.12), Inches(1.55))
    shp_acc.fill.solid(); shp_acc.fill.fore_color.rgb = col; shp_acc.line.fill.background()
    txt(s, num, lx+0.2, ty+0.12, 0.6, 0.5, size=22, bold=True, color=col)
    txt(s, label, lx+0.75, ty+0.15, 3.1, 0.8, size=13, bold=True, color=WHITE, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 3 — INTRODUCTION
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '1. INTRODUCTION', 'Hospital Resource Management & Predictive Analytics')
# three stat boxes
stats = [
    ('18%', 'of avoidable hospital costs\ncaused by LOS inefficiencies', TEAL),
    ('12-15%', 'improvement in bed utilization\nwith ML prediction tools', ACCENT_BLUE),
    ('1.82', 'days RMSE achieved by\nXGBoost (Davoodi & Moradi, 2024)', GOLD),
]
for i, (val, desc, col) in enumerate(stats):
    lx = 0.5 + i * 4.25
    c = box(s, lx, 1.7, 3.9, 2.2, MID_NAVY)
    shp_top = s.shapes.add_shape(1, Inches(lx), Inches(1.7), Inches(3.9), Inches(0.1))
    shp_top.fill.solid(); shp_top.fill.fore_color.rgb = col; shp_top.line.fill.background()
    txt(s, val, lx+0.1, 1.85, 3.7, 0.9, size=40, bold=True, color=col, align=PP_ALIGN.CENTER)
    txt(s, desc, lx+0.1, 2.75, 3.7, 0.9, size=12, color=LIGHT_GREY,
        align=PP_ALIGN.CENTER, wrap=True)
txt(s, 'Key Context', 0.5, 4.05, 12.0, 0.4, size=16, bold=True, color=TEAL)
divider(s, 4.45, w=12.33)
points = [
    'Patient Length of Stay (LOS) is a primary driver of hospital resource consumption and operational efficiency.',
    'ML models — especially XGBoost and Random Forest — now predict LOS with high accuracy across diverse clinical settings.',
    'Rwanda launched the Health Intelligence Centre (HIC) in April 2025 as part of hosting the Global AI Summit for Africa.',
    'Despite national digital progress, private clinics like Legacy Clinic lack data-driven LOS prediction tools.',
]
for i, pt in enumerate(points):
    shp = s.shapes.add_shape(1, Inches(0.5), Inches(4.6 + i*0.54),
                              Inches(0.25), Inches(0.25))
    shp.fill.solid(); shp.fill.fore_color.rgb = TEAL; shp.line.fill.background()
    txt(s, pt, 0.9, 4.55 + i*0.54, 12.0, 0.5, size=13, color=LIGHT_GREY)
add_morph(s)

# =============================================================================
# SLIDE 4 — BACKGROUND
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '2. BACKGROUND TO THE STUDY', 'Legacy Clinic & Rwanda Healthcare Context')
left_items = [
    'Rwanda\'s HSSP V (2018-2024) & Digital Transformation Policy 2024-2029 prioritize AI in health.',
    'Health Intelligence Centre (HIC) launched April 2025 — national real-time data platform.',
    'Rwanda leads East Africa in digital health: HMIS, RapidSMS, national telemedicine program.',
    '68% of Kigali private clinic administrators cite bed management as top operational challenge (Muhoza et al., 2024).',
]
right_items = [
    'Legacy Clinic: private facility in Kigali — Internal Medicine, Surgery, OB/GYN, Paediatrics.',
    'Current system: manual admission logs + basic HIS — no predictive analytics.',
    'Peak periods create significant bed pressure and delayed emergency patient transfers.',
    'No validated ML-based LOS prediction system exists at any private clinic in Rwanda (Nshimiyimana et al., 2024).',
]
box(s, 0.4, 1.6, 5.9, 5.6, MID_NAVY)
box(s, 6.9, 1.6, 5.9, 5.6, MID_NAVY)
shp_l = s.shapes.add_shape(1, Inches(0.4), Inches(1.6), Inches(5.9), Inches(0.08))
shp_l.fill.solid(); shp_l.fill.fore_color.rgb = TEAL; shp_l.line.fill.background()
shp_r = s.shapes.add_shape(1, Inches(6.9), Inches(1.6), Inches(5.9), Inches(0.08))
shp_r.fill.solid(); shp_r.fill.fore_color.rgb = GOLD; shp_r.line.fill.background()
txt(s, 'Rwanda Healthcare Context', 0.6, 1.7, 5.5, 0.45,
    size=13, bold=True, color=TEAL)
txt(s, 'Legacy Clinic Profile', 7.1, 1.7, 5.5, 0.45,
    size=13, bold=True, color=GOLD)
for i, pt in enumerate(left_items):
    txt(s, f'  {pt}', 0.55, 2.25 + i * 1.15, 5.6, 1.0,
        size=12, color=LIGHT_GREY, wrap=True)
for i, pt in enumerate(right_items):
    txt(s, f'  {pt}', 7.05, 2.25 + i * 1.15, 5.6, 1.0,
        size=12, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 5 — PROBLEM STATEMENT
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '3. STATEMENT OF THE PROBLEM', 'The operational gap at Legacy Clinic, Kigali')
# main problem statement box
c = box(s, 0.4, 1.65, 12.5, 1.5, RGBColor(0x6B,0x00,0x00))
shp_acc = s.shapes.add_shape(1, Inches(0.4), Inches(1.65), Inches(0.14), Inches(1.5))
shp_acc.fill.solid(); shp_acc.fill.fore_color.rgb = GOLD; shp_acc.line.fill.background()
txt(s,
    'Legacy Clinic in Kigali, Rwanda currently lacks a systematic, data-driven mechanism '
    'for predicting how long individual patients will remain hospitalized after admission.',
    0.7, 1.75, 12.0, 1.2, size=14, bold=True, color=WHITE, wrap=True)
problems = [
    ('Subjective\nEstimation', 'LOS estimated by nurses & physicians\nbased on intuition alone — inconsistent\nacross staff members', TEAL),
    ('Bed Blocking', 'Overestimated LOS keeps beds occupied\nbeyond necessity, blocking incoming\nemergency patients', ACCENT_BLUE),
    ('Premature\nDischarge', 'Underestimated LOS leads to early\ndischarge — increasing readmission\nrisk and poor outcomes', GOLD),
    ('No Validated\nLocal System', 'No ML-based LOS prediction tool\nexists at any private clinic in Rwanda\n(Nshimiyimana et al., 2024)', RGBColor(0xFF,0x6B,0x6B)),
]
for i, (title, desc, col) in enumerate(problems):
    lx = 0.4 + i * 3.2
    c2 = box(s, lx, 3.35, 3.0, 3.7, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(3.35), Inches(3.0), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, title, lx+0.1, 3.5, 2.8, 0.75, size=14, bold=True, color=col,
        align=PP_ALIGN.CENTER, wrap=True)
    txt(s, desc, lx+0.1, 4.35, 2.8, 2.4, size=11.5, color=LIGHT_GREY,
        align=PP_ALIGN.CENTER, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 6 — GENERAL OBJECTIVE
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '4. RESEARCH OBJECTIVES', 'What this research aims to achieve')
# general objective
c = box(s, 0.4, 1.65, 12.5, 1.45, MID_NAVY)
shp_acc2 = s.shapes.add_shape(1, Inches(0.4), Inches(1.65), Inches(0.14), Inches(1.45))
shp_acc2.fill.solid(); shp_acc2.fill.fore_color.rgb = TEAL; shp_acc2.line.fill.background()
txt(s, 'GENERAL OBJECTIVE', 0.7, 1.72, 4.0, 0.4, size=12, bold=True, color=TEAL)
txt(s,
    'To design, develop, and evaluate a machine learning-based Patient Length-of-Stay '
    'Predictor that provides accurate hospitalization duration forecasts at Legacy Clinic, '
    'Kigali, to support hospital bed allocation and resource planning.',
    0.7, 2.1, 12.0, 0.9, size=13, color=WHITE, wrap=True)
# 4 specific objectives
objs = [
    'Analyze and preprocess the MIMIC-III clinical dataset and Legacy Clinic admission records to identify key features influencing patient LOS.',
    'Develop and compare ML models (XGBoost and Random Forest) and select the optimal model based on RMSE, MAE, and R\u00b2.',
    'Design and implement a full-stack web application with Flask REST API backend and React.js frontend for clinical staff at Legacy Clinic.',
    'Evaluate system usability and clinical utility through structured testing and System Usability Scale (SUS) assessment with healthcare staff.',
]
txt(s, 'SPECIFIC OBJECTIVES', 0.4, 3.25, 5.0, 0.4, size=13, bold=True, color=TEAL)
divider(s, 3.6, w=12.33)
for i, obj in enumerate(objs):
    lx = 0.4 if i % 2 == 0 else 6.85
    ty = 3.75 if i < 2 else 5.2
    c2 = box(s, lx, ty, 6.2, 1.2, MID_NAVY)
    num_badge(s, i+1, lx+0.1, ty+0.1)
    txt(s, obj, lx+0.75, ty+0.1, 5.3, 1.0, size=11.5, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 7 — RESEARCH QUESTIONS
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '5. RESEARCH QUESTIONS', 'Four questions aligned with four objectives')
rqs = [
    ('RQ 1', 'Which patient admission features (demographic, clinical, and diagnostic) are the most significant predictors of LOS at Legacy Clinic, and how can these features be extracted and preprocessed from MIMIC-III and Legacy Clinic records?', TEAL),
    ('RQ 2', 'Which machine learning model — XGBoost or Random Forest — produces the most accurate LOS predictions, and what evaluation metrics best capture model performance in this healthcare context?', ACCENT_BLUE),
    ('RQ 3', 'How can the trained LOS prediction model be effectively integrated into a full-stack web application using Flask REST API and React.js frontend accessible to clinical staff at Legacy Clinic?', GOLD),
    ('RQ 4', 'How do healthcare staff at Legacy Clinic evaluate the usability and clinical utility of the Patient LOS Predictor system based on SUS assessment and structured testing?', RGBColor(0xFF,0x6B,0x6B)),
]
for i, (rq_num, rq_text, col) in enumerate(rqs):
    ty = 1.65 + i * 1.42
    c = box(s, 0.4, ty, 12.5, 1.28, MID_NAVY)
    shp_acc = s.shapes.add_shape(1, Inches(0.4), Inches(ty), Inches(0.14), Inches(1.28))
    shp_acc.fill.solid(); shp_acc.fill.fore_color.rgb = col; shp_acc.line.fill.background()
    badge = box(s, 0.65, ty+0.35, 0.9, 0.55, col)
    txt(s, rq_num, 0.65, ty+0.35, 0.9, 0.55, size=12, bold=True,
        color=DARK_NAVY, align=PP_ALIGN.CENTER)
    txt(s, rq_text, 1.7, ty+0.15, 11.0, 1.0, size=12.5, color=WHITE, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 8 — OBJECTIVES vs RQ ALIGNMENT
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '6. OBJECTIVES & RESEARCH QUESTIONS ALIGNMENT',
             'Each objective directly maps to one research question')
headers = ['#', 'Specific Objective', 'Research Question']
col_widths = [0.5, 5.8, 5.8]
col_starts = [0.4, 1.1, 7.1]
ty_h = 1.65
c_h = box(s, 0.4, ty_h, 12.5, 0.52, TEAL)
for j, (hdr, cw, cx) in enumerate(zip(headers, col_widths, col_starts)):
    txt(s, hdr, cx+0.1, ty_h+0.08, cw-0.1, 0.38,
        size=13, bold=True, color=DARK_NAVY, align=PP_ALIGN.LEFT)
rows = [
    ('1',
     'Analyze & preprocess MIMIC-III and Legacy Clinic records to identify key LOS features.',
     'Which admission features are the most significant LOS predictors?'),
    ('2',
     'Develop & compare XGBoost and Random Forest models based on RMSE, MAE, and R\u00b2.',
     'Which ML model produces the most accurate LOS predictions?'),
    ('3',
     'Design & implement a Flask REST API + React.js full-stack web application.',
     'How can the LOS model be integrated into a usable clinical web application?'),
    ('4',
     'Evaluate system usability & clinical utility through SUS assessment.',
     'How do healthcare staff evaluate usability and utility via SUS?'),
]
row_colors = [MID_NAVY, RGBColor(0x0F,0x25,0x4A), MID_NAVY, RGBColor(0x0F,0x25,0x4A)]
for i, (r0, r1, r2) in enumerate(rows):
    ty_r = 2.25 + i * 1.22
    c_r = box(s, 0.4, ty_r, 12.5, 1.12, row_colors[i])
    shp_div = s.shapes.add_shape(1, Inches(1.0), Inches(ty_r), Inches(0.04), Inches(1.12))
    shp_div.fill.solid(); shp_div.fill.fore_color.rgb = TEAL; shp_div.line.fill.background()
    shp_div2 = s.shapes.add_shape(1, Inches(7.0), Inches(ty_r), Inches(0.04), Inches(1.12))
    shp_div2.fill.solid(); shp_div2.fill.fore_color.rgb = TEAL; shp_div2.line.fill.background()
    txt(s, r0, 0.5, ty_r+0.3, 0.5, 0.55, size=18, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    txt(s, r1, 1.15, ty_r+0.1, 5.7, 0.95, size=12, color=LIGHT_GREY, wrap=True)
    txt(s, r2, 7.1, ty_r+0.1, 5.7, 0.95, size=12, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 9 — SIGNIFICANCE
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '7. SIGNIFICANCE OF THE STUDY', 'Why this research matters')
sigs = [
    ('STUDENT\nINTEREST', [
        'Applies ML, data science, full-stack development & database engineering',
        'Bridges academic theory with professional practice',
        'Positions researcher in health informatics — high-growth field in Rwanda',
        'WHO (2024): 340% increase in demand for health data scientists by 2030',
    ], TEAL, 0.4),
    ('INSTITUTIONAL\nINTEREST', [
        'Advances UOK\'s mission of innovation-driven research',
        'Provides Legacy Clinic with a practical bed management tool',
        'Contributes evidence for Rwanda\'s Digital Transformation Policy 2024-2029',
        'Demonstrates UOK graduates\' capacity for cutting-edge healthcare AI',
    ], ACCENT_BLUE, 4.55),
    ('PUBLIC\nINTEREST', [
        'Ensures beds are available to patients when they need them',
        'Reduces premature discharges and prevents bed blocking',
        'Improves patient experience without major capital investment',
        'Aligns with Rwanda Vision 2050 & universal health coverage goals',
    ], GOLD, 8.7),
]
for title, items, col, lx in sigs:
    c = box(s, lx, 1.65, 4.0, 5.6, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(1.65), Inches(4.0), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, title, lx+0.1, 1.8, 3.8, 0.7, size=13, bold=True, color=col,
        align=PP_ALIGN.CENTER, wrap=True)
    divider(s, 2.52, color=col, l=lx+0.1, w=3.8, h=0.03)
    for i, item in enumerate(items):
        txt(s, f'- {item}', lx+0.15, 2.6 + i*0.98, 3.7, 0.85,
            size=11.5, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 10 — SCOPE
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '8. SCOPE OF THE STUDY', 'Boundaries and focus areas')
scopes = [
    ('GEOGRAPHICAL\nSCOPE', 'Legacy Clinic, Kigali, Rwanda\n\nKigali: Rwanda\'s most digitally advanced city, diverse patient population, growing private health sector.\n\nSystem designed to be transferable to other Rwandan facilities.', TEAL, 0.4),
    ('TIME\nSCOPE', '14-Week Research Plan\n\nWk 1-2: Literature review & data acquisition\nWk 3-6: Preprocessing & ML model training\nWk 7-10: Flask API + React.js development\nWk 11-14: Testing, SUS evaluation & submission', ACCENT_BLUE, 4.55),
    ('CONTENT\nSCOPE', 'Covers: Inpatient LOS prediction — Internal Medicine, Surgery, OB/GYN, Paediatrics\n\nStack: Python, XGBoost, Flask, React.js, PostgreSQL, SHAP\n\nExcludes: Clinical diagnoses, treatment decisions, EHR replacement', GOLD, 8.7),
]
for title, body, col, lx in scopes:
    c = box(s, lx, 1.65, 4.0, 5.6, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(1.65), Inches(4.0), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, title, lx+0.1, 1.8, 3.8, 0.7, size=13, bold=True, color=col,
        align=PP_ALIGN.CENTER, wrap=True)
    divider(s, 2.52, color=col, l=lx+0.1, w=3.8, h=0.03)
    txt(s, body, lx+0.15, 2.65, 3.7, 4.4, size=11.5, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 11 — LITERATURE REVIEW HIGHLIGHTS
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '9. LITERATURE REVIEW HIGHLIGHTS', 'Key empirical evidence supporting this research')
findings = [
    ('Davoodi & Moradi (2024)', 'Systematic review of 63 LOS studies (2019-2024):\nXGBoost achieves pooled RMSE of 1.82 days\n— best performing model across all settings.', TEAL, 0.4, 1.65),
    ('Peng et al. (2023)', '287,341 admissions across 6 hospitals:\nXGBoost MAE 1.41 days — outperforms LSTM\nand RF for admission-time prediction.', ACCENT_BLUE, 6.85, 1.65),
    ('Barnes et al. (2023)', 'NHS multi-hospital deployment:\n14% reduction in bed-blocking episodes\n9% fewer elective admission cancellations.', GOLD, 0.4, 4.0),
    ('Nshimiyimana et al. (2024)', 'Rwanda landscape review: LOS prediction\nentirely unexplored in Rwanda as of 2024.\nThis research fills a critical national gap.', RGBColor(0xFF,0x6B,0x6B), 6.85, 4.0),
]
for title, body, col, lx, ty in findings:
    c = box(s, lx, ty, 6.1, 2.1, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(ty), Inches(6.1), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, title, lx+0.15, ty+0.15, 5.8, 0.45, size=13, bold=True, color=col)
    txt(s, body, lx+0.15, ty+0.6, 5.8, 1.35, size=12, color=LIGHT_GREY, wrap=True)
# research gap banner
c_gap = box(s, 0.4, 6.3, 12.5, 0.9, RGBColor(0x00,0x40,0x30))
shp_gap = s.shapes.add_shape(1, Inches(0.4), Inches(6.3), Inches(0.14), Inches(0.9))
shp_gap.fill.solid(); shp_gap.fill.fore_color.rgb = TEAL; shp_gap.line.fill.background()
txt(s, 'RESEARCH GAP:  No end-to-end ML LOS prediction system has been deployed at a private healthcare facility in Rwanda. This research directly fills that gap.',
    0.7, 6.38, 12.0, 0.7, size=12, bold=True, color=WHITE, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 12 — CONCEPTUAL FRAMEWORK
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '10. CONCEPTUAL FRAMEWORK', 'Four direct users — one integrated system')
# Central system box
c_sys = box(s, 4.8, 2.5, 3.7, 2.8, TEAL)
txt(s, 'PATIENT LOS\nPREDICTOR SYSTEM', 4.85, 2.65, 3.6, 0.7,
    size=12, bold=True, color=DARK_NAVY, align=PP_ALIGN.CENTER, wrap=True)
txt(s, 'Flask API\nXGBoost ML Model\nPostgreSQL DB\nSHAP Engine', 5.0, 3.35, 3.3, 1.7,
    size=11, color=DARK_NAVY, align=PP_ALIGN.CENTER, wrap=True)

# Actor 1 — Admitting Nurse (top-left)
c_n = box(s, 0.3, 1.65, 3.8, 2.3, MID_NAVY)
shp_n = s.shapes.add_shape(1, Inches(0.3), Inches(1.65), Inches(3.8), Inches(0.08))
shp_n.fill.solid(); shp_n.fill.fore_color.rgb = TEAL; shp_n.line.fill.background()
txt(s, 'ADMITTING NURSE', 0.45, 1.75, 3.5, 0.38, size=12, bold=True, color=TEAL)
txt(s, 'Enters patient data at admission:\nAge, Gender, Diagnosis, Admission\nType, Department, Insurance, Vitals',
    0.45, 2.15, 3.5, 1.3, size=11, color=LIGHT_GREY, wrap=True)
# arrow nurse -> system
arr1 = s.shapes.add_shape(9, Inches(4.1), Inches(2.65), Inches(0.7), Inches(0.08))
arr1.fill.solid(); arr1.fill.fore_color.rgb = TEAL; arr1.line.fill.background()
txt(s, 'Patient\nData In', 3.9, 2.45, 0.9, 0.45, size=8, color=TEAL, align=PP_ALIGN.CENTER)

# Actor 2 — Attending Physician (bottom-left)
c_p = box(s, 0.3, 4.2, 3.8, 2.3, MID_NAVY)
shp_p = s.shapes.add_shape(1, Inches(0.3), Inches(4.2), Inches(3.8), Inches(0.08))
shp_p.fill.solid(); shp_p.fill.fore_color.rgb = ACCENT_BLUE; shp_p.line.fill.background()
txt(s, 'ATTENDING PHYSICIAN', 0.45, 4.3, 3.5, 0.38, size=12, bold=True, color=ACCENT_BLUE)
txt(s, 'Views LOS prediction for:\nDischarge planning & care\npathway decisions.\nFlags clinical deviations.',
    0.45, 4.7, 3.5, 1.5, size=11, color=LIGHT_GREY, wrap=True)
arr2 = s.shapes.add_shape(9, Inches(4.1), Inches(4.55), Inches(0.7), Inches(0.08))
arr2.fill.solid(); arr2.fill.fore_color.rgb = ACCENT_BLUE; arr2.line.fill.background()
txt(s, 'Views\nPrediction', 3.9, 4.35, 0.9, 0.45, size=8, color=ACCENT_BLUE, align=PP_ALIGN.CENTER)

# Arrow back to nurse/physician from system
arr_back = s.shapes.add_shape(9, Inches(3.8), Inches(3.1), Inches(0.7), Inches(0.08))
arr_back.fill.solid(); arr_back.fill.fore_color.rgb = GOLD; arr_back.line.fill.background()
txt(s, 'LOS Prediction\n+ Risk Category\n+ Top 3 Factors', 3.5, 3.2, 1.2, 0.6,
    size=7.5, color=GOLD, align=PP_ALIGN.CENTER)

# Actor 3 — Hospital Administrator (right)
c_a = box(s, 9.2, 2.4, 3.8, 2.5, MID_NAVY)
shp_a = s.shapes.add_shape(1, Inches(9.2), Inches(2.4), Inches(3.8), Inches(0.08))
shp_a.fill.solid(); shp_a.fill.fore_color.rgb = GOLD; shp_a.line.fill.background()
txt(s, 'HOSPITAL ADMINISTRATOR', 9.35, 2.5, 3.5, 0.38, size=11, bold=True, color=GOLD)
txt(s, 'Views analytics dashboard:\nBed occupancy & dept pressure\nAdmission & staffing decisions\nRecords actual LOS at discharge',
    9.35, 2.9, 3.5, 1.8, size=11, color=LIGHT_GREY, wrap=True)
arr3 = s.shapes.add_shape(9, Inches(8.5), Inches(2.85), Inches(0.7), Inches(0.08))
arr3.fill.solid(); arr3.fill.fore_color.rgb = GOLD; arr3.line.fill.background()
txt(s, 'Analytics &\nDecision Data', 8.4, 2.65, 1.05, 0.45, size=8, color=GOLD, align=PP_ALIGN.CENTER)
# feedback arrow
arr_fb = s.shapes.add_shape(9, Inches(8.5), Inches(4.3), Inches(0.7), Inches(0.08))
arr_fb.fill.solid(); arr_fb.fill.fore_color.rgb = RGBColor(0xFF,0x6B,0x6B); arr_fb.line.fill.background()
txt(s, 'Actual LOS\nFeedback', 8.4, 4.1, 1.05, 0.45, size=8,
    color=RGBColor(0xFF,0x6B,0x6B), align=PP_ALIGN.CENTER)

# Actor 4 — IT/System Admin (bottom)
c_it = box(s, 4.7, 5.55, 3.9, 1.7, MID_NAVY)
shp_it = s.shapes.add_shape(1, Inches(4.7), Inches(5.55), Inches(3.9), Inches(0.08))
shp_it.fill.solid(); shp_it.fill.fore_color.rgb = RGBColor(0xAA,0x66,0xFF)
shp_it.line.fill.background()
txt(s, 'SYSTEM ADMINISTRATOR (IT)', 4.85, 5.65, 3.6, 0.38,
    size=11, bold=True, color=RGBColor(0xAA,0x66,0xFF))
txt(s, 'Manages users, monitors server,\nretrains ML model, ensures security & backups',
    4.85, 6.05, 3.6, 0.95, size=11, color=LIGHT_GREY, wrap=True)
arr4 = s.shapes.add_shape(9, Inches(6.3), Inches(5.3), Inches(0.08), Inches(0.25))
arr4.fill.solid(); arr4.fill.fore_color.rgb = RGBColor(0xAA,0x66,0xFF); arr4.line.fill.background()
add_morph(s)

# =============================================================================
# SLIDE 13 — RESEARCH METHODOLOGY
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '11. RESEARCH METHODOLOGY', 'Design Science Research + Mixed Methods')
# DSR 3 cycles
cycles = [
    ('RELEVANCE\nCYCLE', 'Problem identified through\nstakeholder engagement at\nLegacy Clinic, supported by\nMuhoza et al. (2024)', TEAL, 0.4),
    ('RIGOR\nCYCLE', 'System grounded in MIMIC-IV\nbenchmark, XGBoost validation\n(Davoodi & Moradi, 2024),\nSHAP interpretability framework', ACCENT_BLUE, 4.55),
    ('DESIGN\nCYCLE', 'Iterative: Data preprocessing\nModel training & comparison\nFlask API + React.js build\nTesting & usability evaluation', GOLD, 8.7),
]
for title, body, col, lx in cycles:
    c = box(s, lx, 1.65, 4.0, 2.8, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(1.65), Inches(4.0), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, title, lx+0.1, 1.8, 3.8, 0.7, size=14, bold=True, color=col,
        align=PP_ALIGN.CENTER, wrap=True)
    txt(s, body, lx+0.1, 2.55, 3.8, 1.75, size=12, color=LIGHT_GREY,
        align=PP_ALIGN.CENTER, wrap=True)
    arrow_box = s.shapes.add_shape(1, Inches(lx+1.4), Inches(4.55), Inches(1.2), Inches(0.4))
    arrow_box.fill.solid(); arrow_box.fill.fore_color.rgb = col; arrow_box.line.fill.background()
    txt(s, 'DSR', lx+1.4, 4.55, 1.2, 0.4, size=12, bold=True, color=DARK_NAVY, align=PP_ALIGN.CENTER)

# mixed methods
c_mm = box(s, 0.4, 5.1, 12.5, 2.15, RGBColor(0x0F,0x25,0x4A))
shp_mm = s.shapes.add_shape(1, Inches(0.4), Inches(5.1), Inches(0.14), Inches(2.15))
shp_mm.fill.solid(); shp_mm.fill.fore_color.rgb = TEAL; shp_mm.line.fill.background()
txt(s, 'MIXED-METHODS EVALUATION', 0.7, 5.17, 5.0, 0.4, size=13, bold=True, color=TEAL)
txt(s, 'QUANTITATIVE: ML metrics (RMSE, MAE, R\u00b2)  +  SUS usability scores (0-100 scale)',
    0.7, 5.6, 12.0, 0.45, size=12, color=WHITE)
txt(s, 'QUALITATIVE: Semi-structured interviews (5-7 questions) with all four direct user categories at Legacy Clinic',
    0.7, 6.05, 12.0, 0.45, size=12, color=LIGHT_GREY)
txt(s, 'Ensures comprehensive assessment of both TECHNICAL ACCURACY and OPERATIONAL UTILITY',
    0.7, 6.5, 12.0, 0.45, size=12, bold=True, color=GOLD)
add_morph(s)

# =============================================================================
# SLIDE 14 — AREA OF STUDY
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '12. AREA OF STUDY', 'Legacy Clinic, Kigali, Rwanda')
# left: clinic info
c_l = box(s, 0.4, 1.65, 6.0, 5.6, MID_NAVY)
shp_tl = s.shapes.add_shape(1, Inches(0.4), Inches(1.65), Inches(6.0), Inches(0.08))
shp_tl.fill.solid(); shp_tl.fill.fore_color.rgb = TEAL; shp_tl.line.fill.background()
txt(s, 'LEGACY CLINIC PROFILE', 0.6, 1.75, 5.6, 0.4, size=14, bold=True, color=TEAL)
clinic_info = [
    'Type: Private inpatient healthcare facility',
    'Location: Kigali, Rwanda',
    'Departments: Internal Medicine, Surgery,\n  Obstetrics & Gynaecology, Paediatrics',
    'Services: Inpatient wards, Emergency unit,\n  Outpatient consultations',
    'Current System: Manual admission logs +\n  basic hospital information system',
    'Challenge: No data-driven LOS prediction —\n  relies on clinical intuition alone',
    'Cooperation: Management granted access\n  for data collection & SUS evaluation',
]
for i, info in enumerate(clinic_info):
    shp = s.shapes.add_shape(1, Inches(0.6), Inches(2.25+i*0.47),
                              Inches(0.18), Inches(0.18))
    shp.fill.solid(); shp.fill.fore_color.rgb = TEAL; shp.line.fill.background()
    txt(s, info, 0.9, 2.2+i*0.47, 5.3, 0.45, size=12, color=LIGHT_GREY, wrap=True)

# right: why kigali
c_r = box(s, 6.65, 1.65, 6.25, 5.6, MID_NAVY)
shp_tr = s.shapes.add_shape(1, Inches(6.65), Inches(1.65), Inches(6.25), Inches(0.08))
shp_tr.fill.solid(); shp_tr.fill.fore_color.rgb = GOLD; shp_tr.line.fill.background()
txt(s, 'WHY KIGALI?', 6.85, 1.75, 5.8, 0.4, size=14, bold=True, color=GOLD)
kigali = [
    '68% of Kigali private clinic admins cite\nbed management as top operational challenge\n(Muhoza et al., 2024)',
    'Rwanda\'s most digitally advanced city —\nhighest private healthcare facility density',
    'Growing urban patient population driven\nby rapid urbanization & population growth',
    'Highest digital readiness & smartphone\npenetration among clinical staff',
    'Aligned with Rwanda Digital Transformation\nPolicy 2024-2029 & Vision 2050 goals',
]
for i, info in enumerate(kigali):
    shp = s.shapes.add_shape(1, Inches(6.85), Inches(2.25+i*0.98),
                              Inches(0.18), Inches(0.18))
    shp.fill.solid(); shp.fill.fore_color.rgb = GOLD; shp.line.fill.background()
    txt(s, info, 7.15, 2.2+i*0.98, 5.5, 0.85, size=12, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 15 — POPULATION & SAMPLE SIZE TABLE
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '13. POPULATION & SAMPLE SIZE', 'Table 1: Full Population and Sample Summary')
# table
headers_t = ['Category', 'Target Pop. (N)', 'Margin of Error (e)', 'Sample Size (n)', 'Actual Participants']
col_w = [3.2, 1.85, 1.85, 1.85, 1.95]
col_x = [0.35, 3.55, 5.4, 7.25, 9.1]
ty_h = 1.65
hdr_box = box(s, 0.35, ty_h, 12.75, 0.5, TEAL)
for j, (hdr, cw, cx) in enumerate(zip(headers_t, col_w, col_x)):
    txt(s, hdr, cx+0.07, ty_h+0.07, cw-0.1, 0.38,
        size=11, bold=True, color=DARK_NAVY, align=PP_ALIGN.CENTER)
table_data = [
    ('MIMIC-IV Records', '299,712', '5%', '25,000', '25,000', TEAL),
    ('Legacy Clinic Records', '~700', '5%', '254', 'All eligible', TEAL),
    ('Admitting Nurses (SUS)', '~12', '5%', 'All', 'All available', ACCENT_BLUE),
    ('Attending Physicians (SUS)', '~7', '5%', 'All', 'All available', ACCENT_BLUE),
    ('Hospital Administrators (SUS)', '~3', '5%', 'All', 'All available', ACCENT_BLUE),
    ('System Administrator / IT (SUS)', '~2', '5%', 'All', 'All available', ACCENT_BLUE),
    ('TOTAL', '~300,436', '5%', '~25,278', '25,000 + All eligible', GOLD),
]
row_bgs = [MID_NAVY, RGBColor(0x0F,0x25,0x4A)] * 4
for i, (row, bg_c) in enumerate(zip(table_data, row_bgs)):
    ty_r = 2.2 + i * 0.67
    is_total = row[0] == 'TOTAL'
    rc = box(s, 0.35, ty_r, 12.75, 0.62,
             RGBColor(0x00,0x40,0x30) if is_total else bg_c)
    accent_col = row[5]
    shp_acc_t = s.shapes.add_shape(1, Inches(0.35), Inches(ty_r), Inches(0.1), Inches(0.62))
    shp_acc_t.fill.solid(); shp_acc_t.fill.fore_color.rgb = accent_col; shp_acc_t.line.fill.background()
    cells = [row[0], row[1], row[2], row[3], row[4]]
    for j, (cell, cw, cx) in enumerate(zip(cells, col_w, col_x)):
        txt(s, cell, cx+0.07, ty_r+0.12, cw-0.1, 0.42,
            size=11.5 if not is_total else 12,
            bold=is_total, color=GOLD if is_total else WHITE,
            align=PP_ALIGN.CENTER)
# formula note
txt(s, "Slovin's Formula:  n = N / (1 + N \u00d7 e\u00b2)   |   For N=700, e=0.05  \u2192  n = 254 records (minimum Legacy Clinic validation set)",
    0.35, 6.85, 12.75, 0.45, size=11, color=LIGHT_TEAL, italic=True)
add_morph(s)

# =============================================================================
# SLIDE 16 — DATA COLLECTION TOOLS
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '14. DATA COLLECTION TOOLS', 'Four instruments aligned with four objectives')
tools = [
    ('01', 'MIMIC-IV\nClinical Database', 'Primary ML training data\n299,712 ICU admissions\nICD-10 diagnoses, vitals,\nlab results, LOS outcomes\nAccess via PhysioNet platform', TEAL, 0.35, 1.65),
    ('02', 'Legacy Clinic\nAdmission Records', 'Local validation dataset\nRecords from 2022-2025\nAge, gender, diagnosis,\ninsurance, LOS outcomes\nFully de-identified by clinic', ACCENT_BLUE, 6.85, 1.65),
    ('03', 'System Usability\nScale (SUS)', '10-item validated questionnaire\n5-point Likert scale\nScore 0-100 (>68 = good usability)\nAdministered to all 4 user\ncategories at Legacy Clinic', GOLD, 0.35, 4.55),
    ('04', 'Semi-Structured\nInterview Guide', '5-7 open-ended questions\n15-20 min per interview\nTargets all 4 direct users:\nNurse, Physician, Admin, IT\nThematic analysis applied', RGBColor(0xAA,0x66,0xFF), 6.85, 4.55),
]
for num, title, body, col, lx, ty in tools:
    c = box(s, lx, ty, 6.1, 2.7, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(ty), Inches(6.1), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    num_b = box(s, lx+0.15, ty+0.15, 0.55, 0.55, col)
    txt(s, num, lx+0.15, ty+0.15, 0.55, 0.55, size=16, bold=True,
        color=DARK_NAVY, align=PP_ALIGN.CENTER)
    txt(s, title, lx+0.85, ty+0.15, 5.1, 0.65, size=13, bold=True, color=col, wrap=True)
    txt(s, body, lx+0.15, ty+0.85, 5.8, 1.7, size=11.5, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 17 — DATA ANALYSIS & ETHICAL CONSIDERATIONS
# =============================================================================
s = blank_slide()
bg_gradient(s)
slide_header(s, '15. ANALYSIS & ETHICS', 'How data will be analysed and research ethics')
# analysis
c_an = box(s, 0.35, 1.65, 6.1, 5.6, MID_NAVY)
shp_an = s.shapes.add_shape(1, Inches(0.35), Inches(1.65), Inches(6.1), Inches(0.08))
shp_an.fill.solid(); shp_an.fill.fore_color.rgb = TEAL; shp_an.line.fill.background()
txt(s, 'DATA ANALYSIS METHODS', 0.55, 1.75, 5.7, 0.38, size=13, bold=True, color=TEAL)
analysis_items = [
    ('SHAP Feature Importance', 'Ranks top 15 LOS predictors — bar chart + summary plot'),
    ('RMSE & MAE', 'Regression accuracy — both XGBoost & RF on 20% test set'),
    ('R\u00b2 Score', 'Variance explained by model — compare both algorithms'),
    ('5-Fold Cross Validation', 'Prevents overfitting — grid search hyperparameter tuning'),
    ('SUS Score Formula', 'Sum (odd items-1) + (5-even items) \u00d7 2.5 = score/100'),
    ('Thematic Analysis', 'Interview transcripts coded for usability, utility & adoption themes'),
]
for i, (title, desc) in enumerate(analysis_items):
    ty_i = 2.2 + i * 0.84
    shp_d = s.shapes.add_shape(1, Inches(0.5), Inches(ty_i), Inches(0.18), Inches(0.18))
    shp_d.fill.solid(); shp_d.fill.fore_color.rgb = TEAL; shp_d.line.fill.background()
    txt(s, title, 0.82, ty_i-0.05, 5.4, 0.35, size=12, bold=True, color=WHITE)
    txt(s, desc, 0.82, ty_i+0.3, 5.4, 0.38, size=11, color=LIGHT_GREY)
# ethics
c_et = box(s, 6.75, 1.65, 6.2, 5.6, MID_NAVY)
shp_et = s.shapes.add_shape(1, Inches(6.75), Inches(1.65), Inches(6.2), Inches(0.08))
shp_et.fill.solid(); shp_et.fill.fore_color.rgb = GOLD; shp_et.line.fill.background()
txt(s, 'ETHICAL CONSIDERATIONS', 6.95, 1.75, 5.8, 0.38, size=13, bold=True, color=GOLD)
ethics = [
    ('Patient De-identification', 'MIMIC-IV: HIPAA Safe Harbour compliant\nLegacy Clinic: de-identified by clinic data officer'),
    ('Informed Consent', 'Written consent from all SUS participants\nVoluntary — right to withdraw at any time'),
    ('Institutional Approval', 'Legacy Clinic management written approval\nUOK Department supervisor authorization'),
    ('Data Security', 'Password-protected encrypted storage\nData deleted after study completion'),
    ('Non-Maleficence', 'System is decision-SUPPORT only\nDoes not replace clinical judgment\nor issue autonomous medical orders'),
]
for i, (title, desc) in enumerate(ethics):
    ty_i = 2.2 + i * 0.98
    shp_d = s.shapes.add_shape(1, Inches(6.95), Inches(ty_i), Inches(0.18), Inches(0.18))
    shp_d.fill.solid(); shp_d.fill.fore_color.rgb = GOLD; shp_d.line.fill.background()
    txt(s, title, 7.28, ty_i-0.05, 5.4, 0.35, size=12, bold=True, color=WHITE)
    txt(s, desc, 7.28, ty_i+0.3, 5.4, 0.55, size=11, color=LIGHT_GREY, wrap=True)
add_morph(s)

# =============================================================================
# SLIDE 18 — CONCLUSION & THANK YOU
# =============================================================================
s = blank_slide()
bg_gradient(s, DARK_NAVY, MID_NAVY)
box(s, 0, 0, 0.18, 7.5, TEAL)
txt(s, 'CONCLUSION & EXPECTED CONTRIBUTIONS', 0.5, 0.3, 12.5, 0.6,
    size=26, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
divider(s, 0.95, color=TEAL, l=0.5, w=12.5)
contributions = [
    ('First ML-based LOS prediction system\ndeployed at a private clinic in Rwanda',       TEAL,        0.5,  1.1),
    ('XGBoost model targeting RMSE < 2.0 days\nand MAE < 1.5 days on clinical data',       ACCENT_BLUE, 4.65, 1.1),
    ('Full-stack clinical DSS: Flask API +\nReact.js dashboard + PostgreSQL backend',       GOLD,        8.8,  1.1),
    ('SHAP-based transparent predictions for\nclinical staff trust & adoption',             TEAL,        0.5,  2.8),
    ('Validated usability (SUS > 68) across\nall 4 direct user categories at Legacy Clinic',ACCENT_BLUE,4.65, 2.8),
    ('Bridges the gap identified by\nNshimiyimana et al. (2024) in Rwanda',                GOLD,        8.8,  2.8),
]
for body, col, lx, ty in contributions:
    c = box(s, lx, ty, 3.9, 1.55, MID_NAVY)
    shp_t = s.shapes.add_shape(1, Inches(lx), Inches(ty), Inches(3.9), Inches(0.08))
    shp_t.fill.solid(); shp_t.fill.fore_color.rgb = col; shp_t.line.fill.background()
    txt(s, body, lx+0.15, ty+0.2, 3.6, 1.15, size=12, color=WHITE, wrap=True)

divider(s, 4.6, color=GOLD, l=0.5, w=12.5)
txt(s, 'THANK YOU', 0.5, 4.8, 12.33, 1.0,
    size=48, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
txt(s, 'Patient Length-of-Stay Predictor  |  Uwera SOLANGE  |  University of Kigali',
    0.5, 5.8, 12.33, 0.45, size=14, color=LIGHT_GREY, align=PP_ALIGN.CENTER)
txt(s, 'Supervisor: Mr. Jean De Dieu MWUNGURA  |  BSc Information Technology  |  April 2026',
    0.5, 6.25, 12.33, 0.4, size=12, color=LIGHT_TEAL, align=PP_ALIGN.CENTER, italic=True)
txt(s, 'QUESTIONS & DISCUSSION', 0.5, 6.75, 12.33, 0.5,
    size=14, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
add_morph(s)

# =============================================================================
# SAVE
# =============================================================================
out = r'C:\Users\kunda\OneDrive\Desktop\Uwera_Solange_LOS_Predictor_Defence.pptx'
prs.save(out)
print(f'Saved: {out}')
print(f'Total slides: {len(prs.slides)}')
