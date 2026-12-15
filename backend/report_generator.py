"""
report_generator.py
PNEUMONET — Professional Medical Diagnostic Report
Canvas-level design: rounded boxes, vertical layout, centred branding.
"""
import io, base64, re
from datetime import datetime
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

# ─────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE
# ─────────────────────────────────────────────────────────────────────────────
C_NAVY      = colors.HexColor("#0A1628")
C_BLUE      = colors.HexColor("#1B3A6B")
C_ACCENT    = colors.HexColor("#1D4ED8")
C_TEAL      = colors.HexColor("#0D9488")
C_SILVER    = colors.HexColor("#F1F5F9")
C_WHITE     = colors.HexColor("#FFFFFF")
C_DARK      = colors.HexColor("#1E293B")
C_MID       = colors.HexColor("#475569")
C_LIGHT     = colors.HexColor("#94A3B8")
C_BORDER    = colors.HexColor("#CBD5E1")
C_RED       = colors.HexColor("#DC2626")
C_RED_BG    = colors.HexColor("#FEF2F2")
C_RED_DARK  = colors.HexColor("#991B1B")
C_GREEN     = colors.HexColor("#16A34A")
C_GREEN_BG  = colors.HexColor("#F0FFF4")
C_GREEN_DRK = colors.HexColor("#14532D")
C_AMBER     = colors.HexColor("#D97706")
C_AMBER_BG  = colors.HexColor("#FFFBEB")

PW, PH = A4
ML, MR = 16*mm, 16*mm
CW = PW - ML - MR

# ─────────────────────────────────────────────────────────────────────────────
# LOW-LEVEL CANVAS PRIMITIVES
# ─────────────────────────────────────────────────────────────────────────────
def _rgb(c):
    return c.red, c.green, c.blue

def rounded_rect(c, x, y, w, h, r=4*mm,
                 fill_color=None, stroke_color=None, line_width=0.5):
    """Draw a rounded rectangle using bezier curves."""
    c.saveState()
    p = c.beginPath()
    p.moveTo(x + r, y)
    p.lineTo(x + w - r, y)
    p.curveTo(x+w-r+r*0.55, y,  x+w, y+r-r*0.55,  x+w, y+r)
    p.lineTo(x+w, y+h-r)
    p.curveTo(x+w, y+h-r+r*0.55,  x+w-r+r*0.55, y+h,  x+w-r, y+h)
    p.lineTo(x+r, y+h)
    p.curveTo(x+r-r*0.55, y+h,  x, y+h-r+r*0.55,  x, y+h-r)
    p.lineTo(x, y+r)
    p.curveTo(x, y+r-r*0.55,  x+r-r*0.55, y,  x+r, y)
    p.close()
    if fill_color:
        c.setFillColor(fill_color)
    if stroke_color:
        c.setStrokeColor(stroke_color)
        c.setLineWidth(line_width)
    if fill_color and stroke_color:
        c.drawPath(p, fill=1, stroke=1)
    elif fill_color:
        c.drawPath(p, fill=1, stroke=0)
    else:
        c.drawPath(p, fill=0, stroke=1)
    c.restoreState()

def rounded_rect_top_only(c, x, y, w, h, r=4*mm, fill_color=None, stroke_color=None, lw=0.5):
    """Rounded only on top corners — for section headers that sit on a box."""
    c.saveState()
    p = c.beginPath()
    p.moveTo(x + r, y + h)
    p.lineTo(x + w - r, y + h)
    p.curveTo(x+w-r+r*0.55, y+h,  x+w, y+h-r+r*0.55,  x+w, y+h-r)
    p.lineTo(x+w, y)
    p.lineTo(x, y)
    p.lineTo(x, y+h-r)
    p.curveTo(x, y+h-r+r*0.55,  x+r-r*0.55, y+h,  x+r, y+h)
    p.close()
    if fill_color: c.setFillColor(fill_color)
    if stroke_color:
        c.setStrokeColor(stroke_color)
        c.setLineWidth(lw)
    if fill_color and stroke_color:
        c.drawPath(p, fill=1, stroke=1)
    elif fill_color:
        c.drawPath(p, fill=1, stroke=0)
    else:
        c.drawPath(p, fill=0, stroke=1)
    c.restoreState()

def draw_text(c, text, x, y, font="Helvetica", size=9,
              color=C_DARK, align="left", max_width=None):
    c.saveState()
    c.setFont(font, size)
    c.setFillColor(color)
    if align == "center":
        c.drawCentredString(x, y, text)
    elif align == "right":
        c.drawRightString(x, y, text)
    else:
        c.drawString(x, y, text)
    c.restoreState()

def wrap_text(c, text, x, y, max_width, font="Helvetica", size=9,
              color=C_DARK, line_height=5*mm):
    """Simple word-wrap for canvas text. Returns final y position."""
    c.saveState()
    c.setFont(font, size)
    c.setFillColor(color)
    words = text.split()
    line  = ""
    cur_y = y
    for word in words:
        test = (line + " " + word).strip()
        if c.stringWidth(test, font, size) <= max_width:
            line = test
        else:
            if line:
                c.drawString(x, cur_y, line)
                cur_y -= line_height
            line = word
    if line:
        c.drawString(x, cur_y, line)
        cur_y -= line_height
    c.restoreState()
    return cur_y

def wrap_text_height(text, font, size, max_width, line_height=5*mm):
    """Estimate height needed for wrapped text without drawing."""
    from reportlab.pdfbase.pdfmetrics import stringWidth
    words  = text.split()
    lines  = 0
    line   = ""
    for word in words:
        test = (line + " " + word).strip()
        if stringWidth(test, font, size) <= max_width:
            line = test
        else:
            lines += 1
            line   = word
    lines += 1
    return lines * line_height

def draw_b64_image(c, b64_str, x, y, w, h):
    if b64_str.startswith("data:"):
        b64_str = b64_str.split(",", 1)[1]
    buf = io.BytesIO(base64.b64decode(b64_str))
    reader = ImageReader(buf)
    c.drawImage(reader, x, y, width=w, height=h,
                preserveAspectRatio=True, anchor="c", mask="auto")

def draw_horizontal_rule(c, x, y, w, color=C_BORDER, lw=0.5):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x, y, x+w, y)
    c.restoreState()

# ─────────────────────────────────────────────────────────────────────────────
# COMPOUND WIDGETS
# ─────────────────────────────────────────────────────────────────────────────
def section_card(c, x, y, w, h, title, title_bg=C_BLUE, body_bg=C_WHITE,
                 border_color=C_BORDER, radius=4*mm, lw=0.6):
    """
    A rounded card:  header band on top (rounded top corners only),
    white body below (rounded bottom corners only, square top).
    """
    HEADER_H = 7.5*mm
    body_y   = y
    body_h   = h - HEADER_H
    hdr_y    = y + body_h

    # body
    rounded_rect(c, x, body_y, w, body_h, r=radius,
                 fill_color=body_bg, stroke_color=border_color, line_width=lw)
    # header (overdraws top of body so no gap)
    rounded_rect_top_only(c, x, hdr_y, w, HEADER_H, r=radius,
                          fill_color=title_bg, stroke_color=border_color, lw=lw)
    # header text
    draw_text(c, title.upper(), x + w/2, hdr_y + 2.4*mm,
              font="Helvetica-Bold", size=8, color=C_WHITE, align="center")
    return hdr_y   # returns top of header (= outer top of card)

def label_value_pair(c, x, y, label, value,
                     label_font="Helvetica", label_size=7.5,
                     value_font="Helvetica-Bold", value_size=10,
                     label_color=C_LIGHT, value_color=C_NAVY):
    draw_text(c, label.upper(), x, y,
              font=label_font, size=label_size, color=label_color)
    draw_text(c, value or "Not provided", x, y - 5*mm,
              font=value_font, size=value_size, color=value_color if value else C_LIGHT)

def confidence_bar(c, x, y, w, prediction, confidence, bar_h=4*mm):
    is_p      = prediction == "PNEUMONIA"
    fill_clr  = C_RED   if is_p else C_GREEN
    pct       = confidence
    filled_w  = max(w * pct, 1*mm)
    empty_w   = max(w - filled_w, 0)

    draw_text(c, "AI CONFIDENCE SCORE", x, y + bar_h + 2.5*mm,
              font="Helvetica-Bold", size=7.5, color=C_LIGHT)
    draw_text(c, f"{pct*100:.2f}%", x + w, y + bar_h + 2.5*mm,
              font="Helvetica-Bold", size=8, color=fill_clr, align="right")

    # track
    rounded_rect(c, x, y, w, bar_h, r=2*mm,
                 fill_color=C_BORDER, stroke_color=None)
    # fill
    rounded_rect(c, x, y, filled_w, bar_h, r=2*mm,
                 fill_color=fill_clr, stroke_color=None)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN GENERATOR
# ─────────────────────────────────────────────────────────────────────────────
def generate_pdf_report(patient_info: dict, result_data: dict) -> bytes:
    buf      = io.BytesIO()
    now      = datetime.now()
    rid      = f"PN-{now.strftime('%Y%m%d%H%M%S')}"
    gen_time = now.strftime("%d %b %Y  %H:%M")

    prediction = result_data.get("prediction", "UNKNOWN")
    confidence = float(result_data.get("confidence", 0.0))
    is_p       = prediction == "PNEUMONIA"

    p_name  = patient_info.get("name",         "") or "Not Provided"
    p_age   = patient_info.get("age",          "") or "—"
    p_sex   = patient_info.get("sex",          "") or "—"
    p_blood = patient_info.get("blood_group",  "") or "—"

    severity    = result_data.get("severity",              "—")
    explanation = result_data.get("condition_explanation", "—")
    treatment   = re.sub(r'<[^>]+>', '', result_data.get("treatment_recommendations", "—"))

    c = rl_canvas.Canvas(buf, pagesize=A4)
    c.setTitle("PNEUMONET Diagnostic Report")
    c.setAuthor("PNEUMONET AI System")
    c.setSubject("Pneumonia Diagnostic Report")

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE 1
    # ═══════════════════════════════════════════════════════════════════════
    CX = PW / 2   # centre x

    # ── FULL-WIDTH TOP HEADER ────────────────────────────────────────────
    HDR_H = 42*mm
    c.setFillColor(C_NAVY)
    c.rect(0, PH - HDR_H, PW, HDR_H, fill=1, stroke=0)

    # Decorative top-left circle (watermark feel)
    c.saveState()
    c.setFillColor(colors.HexColor("#1B3A6B"))
    c.circle(-8*mm, PH - 4*mm, 28*mm, fill=1, stroke=0)
    c.circle(PW + 6*mm, PH - HDR_H + 4*mm, 22*mm, fill=1, stroke=0)
    c.restoreState()

    # Accent rule at top
    c.setFillColor(C_TEAL)
    c.rect(0, PH - 1.2*mm, PW, 1.2*mm, fill=1, stroke=0)

    # App name — centred, large
    draw_text(c, "PNEUMONET", CX, PH - 13*mm,
              font="Helvetica-Bold", size=26, color=C_WHITE, align="center")

    # Tagline / quote
    draw_text(c, "\"Advancing Respiratory Health Through Intelligent Imaging\"",
              CX, PH - 20*mm,
              font="Helvetica-Oblique", size=9, color=C_LIGHT, align="center")

    # Subtitle line
    draw_text(c, "AI-POWERED CHEST X-RAY PNEUMONIA DIAGNOSTIC REPORT",
              CX, PH - 27*mm,
              font="Helvetica-Bold", size=9, color=colors.HexColor("#93C5FD"), align="center")

    # Date and Report ID — below subtitle
    draw_text(c, f"Report ID: {rid}",
              CX - 30*mm, PH - 34*mm,
              font="Helvetica", size=8, color=C_LIGHT, align="right")
    draw_text(c, f"|", CX - 29*mm, PH - 34*mm,
              font="Helvetica", size=8, color=C_LIGHT)
    draw_text(c, f"Generated: {gen_time}",
              CX - 27*mm, PH - 34*mm,
              font="Helvetica", size=8, color=C_LIGHT)

    # Accent bottom rule on header
    c.setFillColor(C_ACCENT)
    c.rect(0, PH - HDR_H, PW, 2*mm, fill=1, stroke=0)

    # ── BODY STARTS ──────────────────────────────────────────────────────
    body_top = PH - HDR_H - 8*mm
    cur_y    = body_top

    # ── PATIENT INFORMATION CARD ─────────────────────────────────────────
    CARD_X  = ML
    CARD_W  = CW
    CARD_R  = 4*mm

    # Calculate card height for 4 rows of label+value pairs
    PAD  = 5*mm
    ROW_H = 13*mm
    INFO_FIELDS = [
        ("Full Name",    p_name),
        ("Age",          f"{p_age} years" if p_age and p_age != "—" else p_age),
        ("Sex / Gender", p_sex),
        ("Blood Group",  p_blood),
        ("Report ID",    rid),
        ("Report Date",  now.strftime("%d %B %Y")),
        ("Report Time",  now.strftime("%H:%M:%S")),
        ("Examination",  "Digital Chest X-Ray (CXR)"),
    ]
    CARD_BODY_H = len(INFO_FIELDS) * ROW_H + PAD * 2
    HDR_BAND_H  = 7.5*mm
    CARD_H      = CARD_BODY_H + HDR_BAND_H

    # Draw card (it goes downward from cur_y)
    card_bottom = cur_y - CARD_H
    section_card(c, CARD_X, card_bottom, CARD_W, CARD_H,
                 "Patient Information", title_bg=C_BLUE,
                 body_bg=C_WHITE, border_color=C_BORDER, radius=CARD_R)

    # Fill rows — vertical list inside card
    field_y = cur_y - HDR_BAND_H - PAD - 3*mm

    # Divider line in middle of card
    DIVIDER_X = CARD_X + CARD_W * 0.38

    for i, (lbl, val) in enumerate(INFO_FIELDS):
        row_bg = C_SILVER if i % 2 == 0 else C_WHITE
        # Row background strip (inside card)
        c.saveState()
        c.setFillColor(row_bg)
        # Clip to card body
        row_rect_y = field_y - 3*mm
        row_rect_h = ROW_H
        # Keep within card body
        clip_top    = cur_y - HDR_BAND_H
        clip_bottom = card_bottom
        actual_top  = min(row_rect_y + row_rect_h, clip_top)
        actual_bot  = max(row_rect_y, clip_bottom)
        if actual_top > actual_bot:
            c.rect(CARD_X + 0.5, actual_bot, CARD_W - 1, actual_top - actual_bot, fill=1, stroke=0)
        c.restoreState()

        # Thin separator between rows
        if i > 0:
            draw_horizontal_rule(c, CARD_X + 2*mm, field_y + ROW_H - 3*mm,
                                 CARD_W - 4*mm, color=C_BORDER, lw=0.3)

        # Label (left col)
        draw_text(c, lbl.upper(), CARD_X + PAD, field_y + 4.5*mm,
                  font="Helvetica-Bold", size=7.5, color=C_LIGHT)
        # Vertical divider
        c.saveState()
        c.setStrokeColor(C_BORDER)
        c.setLineWidth(0.5)
        c.line(DIVIDER_X, field_y - 2*mm, DIVIDER_X, field_y + ROW_H - 4*mm)
        c.restoreState()
        # Value (right col)
        draw_text(c, val or "Not Provided", DIVIDER_X + PAD, field_y + 4.5*mm,
                  font="Helvetica-Bold", size=9.5, color=C_DARK if val and val != "—" else C_LIGHT)

        field_y -= ROW_H

    cur_y = card_bottom - 7*mm

    # ── DIAGNOSIS RESULT CARD ─────────────────────────────────────────────
    DIAG_H      = 32*mm
    diag_bottom = cur_y - DIAG_H
    diag_bg     = C_RED_BG  if is_p else C_GREEN_BG
    diag_border = C_RED     if is_p else C_GREEN
    diag_dark   = C_RED_DARK if is_p else C_GREEN_DRK
    diag_title  = "Clinical Diagnosis Result"

    section_card(c, CARD_X, diag_bottom, CARD_W, DIAG_H,
                 diag_title, title_bg=diag_dark,
                 body_bg=diag_bg, border_color=diag_border, radius=CARD_R,
                 lw=1.2)

    # Verdict text
    verdict = "PNEUMONIA DETECTED" if is_p else "NORMAL  —  NO PNEUMONIA DETECTED"
    draw_text(c, verdict, CX, diag_bottom + DIAG_H - 7.5*mm - 8*mm,
              font="Helvetica-Bold", size=14, color=diag_border, align="center")

    # Confidence bar
    BAR_X = CARD_X + 10*mm
    BAR_W = CARD_W - 20*mm
    BAR_Y = diag_bottom + 7*mm
    confidence_bar(c, BAR_X, BAR_Y, BAR_W, prediction, confidence, bar_h=4.5*mm)

    cur_y = diag_bottom - 7*mm

    # ── RADIOLOGICAL IMAGES CARD ──────────────────────────────────────────
    IMG_CARD_H  = 85*mm
    img_bottom  = cur_y - IMG_CARD_H

    # Check if it fits on this page
    FOOTER_LIMIT = 18*mm
    if img_bottom < FOOTER_LIMIT:
        # Draw footer and start new page
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        cur_y   = PH - 18*mm
        img_bottom = cur_y - IMG_CARD_H

    section_card(c, CARD_X, img_bottom, CARD_W, IMG_CARD_H,
                 "Radiological Images", title_bg=C_BLUE,
                 body_bg=C_WHITE, border_color=C_BORDER, radius=CARD_R)

    img_inner_top = cur_y - 7.5*mm - 4*mm
    IMG_W = (CARD_W - 14*mm) / 2
    IMG_H = IMG_W * 0.85

    # Orig image box
    OX1 = CARD_X + 4*mm
    OY1 = img_inner_top - IMG_H
    rounded_rect(c, OX1, OY1, IMG_W, IMG_H, r=3*mm,
                 fill_color=C_NAVY, stroke_color=C_BORDER, line_width=0.5)
    try:
        draw_b64_image(c, result_data["original_image"],
                       OX1+1*mm, OY1+1*mm, IMG_W-2*mm, IMG_H-2*mm)
    except Exception:
        draw_text(c, "(image unavailable)", OX1 + IMG_W/2, OY1 + IMG_H/2,
                  font="Helvetica-Oblique", size=8, color=C_LIGHT, align="center")

    # GradCAM image box
    OX2 = CARD_X + CARD_W/2 + 3*mm
    OY2 = OY1
    rounded_rect(c, OX2, OY2, IMG_W, IMG_H, r=3*mm,
                 fill_color=C_NAVY, stroke_color=C_BORDER, line_width=0.5)
    try:
        draw_b64_image(c, result_data["gradcam_image"],
                       OX2+1*mm, OY2+1*mm, IMG_W-2*mm, IMG_H-2*mm)
    except Exception:
        draw_text(c, "(image unavailable)", OX2 + IMG_W/2, OY2 + IMG_H/2,
                  font="Helvetica-Oblique", size=8, color=C_LIGHT, align="center")

    # Image labels
    lbl_y = OY1 - 4*mm
    draw_text(c, "Fig. 1  —  Original Chest X-Ray",
              OX1 + IMG_W/2, lbl_y,
              font="Helvetica-Bold", size=7.5, color=C_MID, align="center")
    draw_text(c, "Fig. 2  —  Highlighted Regions of Interest",
              OX2 + IMG_W/2, lbl_y,
              font="Helvetica-Bold", size=7.5, color=C_MID, align="center")

    cap_y = lbl_y - 4*mm
    draw_text(c, "Unprocessed digital radiograph",
              OX1 + IMG_W/2, cap_y,
              font="Helvetica-Oblique", size=7, color=C_LIGHT, align="center")
    draw_text(c, "Warm regions = AI diagnostic focus areas",
              OX2 + IMG_W/2, cap_y,
              font="Helvetica-Oblique", size=7, color=C_LIGHT, align="center")

    cur_y = img_bottom - 7*mm

    # ── PAGE FOOTER & NEW PAGE ────────────────────────────────────────────
    _draw_footer(c, now, rid, p_name)
    c.showPage()

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE 2
    # ═══════════════════════════════════════════════════════════════════════
    _draw_page2_header(c, PW, PH, CX, rid, gen_time)
    cur_y = PH - 28*mm

    # ── SEVERITY CARD ─────────────────────────────────────────────────────
    sev_bg     = C_RED_BG    if is_p else C_GREEN_BG
    sev_border = C_RED       if is_p else C_GREEN
    sev_dark   = C_RED_DARK  if is_p else C_GREEN_DRK

    SEV_H      = 22*mm
    sev_bottom = cur_y - SEV_H
    section_card(c, CARD_X, sev_bottom, CARD_W, SEV_H,
                 "Severity / Clinical Status",
                 title_bg=sev_dark, body_bg=sev_bg,
                 border_color=sev_border, radius=CARD_R, lw=1)
    draw_text(c, severity,
              CARD_X + CARD_W/2, sev_bottom + SEV_H - 7.5*mm - 7*mm,
              font="Helvetica-Bold", size=12, color=sev_border, align="center")
    cur_y = sev_bottom - 7*mm

    # ── CONDITION EXPLANATION CARD ────────────────────────────────────────
    exp_clean  = explanation.strip()
    exp_tw     = CARD_W - 14*mm
    exp_h_body = wrap_text_height(exp_clean, "Helvetica", 9, exp_tw, 5.2*mm)
    EXP_H      = exp_h_body + 14*mm + 7.5*mm
    exp_bottom = cur_y - EXP_H
    if exp_bottom < FOOTER_LIMIT:
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        _draw_page2_header(c, PW, PH, CX, rid, gen_time)
        cur_y = PH - 28*mm
        exp_bottom = cur_y - EXP_H

    section_card(c, CARD_X, exp_bottom, CARD_W, EXP_H,
                 "Condition Explanation",
                 title_bg=C_BLUE, body_bg=C_WHITE,
                 border_color=C_BORDER, radius=CARD_R)
    wrap_text(c, exp_clean,
              CARD_X + 7*mm, cur_y - 7.5*mm - 7*mm,
              exp_tw, font="Helvetica", size=9,
              color=C_DARK, line_height=5.2*mm)
    cur_y = exp_bottom - 7*mm

    # ── CLINICAL RECOMMENDATIONS CARD ────────────────────────────────────
    treat_lines = [l.strip() for l in treatment.split('\n') if l.strip()]
    tre_tw      = CARD_W - 14*mm
    tre_h_body  = sum(
        wrap_text_height(l, "Helvetica", 9, tre_tw - 6*mm, 5.2*mm) + 2*mm
        for l in treat_lines
    ) + 10*mm
    TRE_H      = tre_h_body + 7.5*mm
    tre_bottom = cur_y - TRE_H
    if tre_bottom < FOOTER_LIMIT:
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        _draw_page2_header(c, PW, PH, CX, rid, gen_time)
        cur_y = PH - 28*mm
        tre_bottom = cur_y - TRE_H

    section_card(c, CARD_X, tre_bottom, CARD_W, TRE_H,
                 "Clinical Recommendations",
                 title_bg=colors.HexColor("#92400E"),
                 body_bg=C_AMBER_BG,
                 border_color=C_AMBER, radius=CARD_R, lw=1)

    t_y = cur_y - 7.5*mm - 7*mm
    for line in treat_lines:
        # Check if numbered line
        m = re.match(r'^(\d+)\.\s*(.*)', line)
        if m:
            num, rest = m.group(1), m.group(2)
            # draw number badge
            rounded_rect(c, CARD_X + 7*mm, t_y - 1.5*mm,
                         5*mm, 5*mm, r=1.5*mm,
                         fill_color=C_AMBER, stroke_color=None)
            draw_text(c, num, CARD_X + 9.5*mm, t_y - 0.3*mm,
                      font="Helvetica-Bold", size=8, color=C_WHITE, align="center")
            used_h = wrap_text(c, rest,
                               CARD_X + 14*mm, t_y,
                               tre_tw - 8*mm, font="Helvetica", size=9,
                               color=C_DARK, line_height=5.2*mm)
            t_y = used_h - 2*mm
        else:
            used_h = wrap_text(c, line,
                               CARD_X + 7*mm, t_y,
                               tre_tw, font="Helvetica", size=9,
                               color=C_DARK, line_height=5.2*mm)
            t_y = used_h - 2*mm
    cur_y = tre_bottom - 7*mm

    # ── AI MODEL TECHNICAL TABLE ──────────────────────────────────────────
    TECH_ROWS = [
        ("Input Resolution",      "224 x 224 pixels  (RGB, normalised)"),
        ("Output Classes",        "NORMAL   |   PNEUMONIA"),
        ("Final Prediction",      prediction),
        ("Confidence Score",      f"{confidence*100:.4f}%"),
    ]
    ROW_H_T   = 8*mm
    TECH_H    = len(TECH_ROWS) * ROW_H_T + 7.5*mm + 4*mm
    tech_bottom = cur_y - TECH_H
    if tech_bottom < FOOTER_LIMIT:
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        _draw_page2_header(c, PW, PH, CX, rid, gen_time)
        cur_y = PH - 28*mm
        tech_bottom = cur_y - TECH_H

    section_card(c, CARD_X, tech_bottom, CARD_W, TECH_H,
                 "AI Model Technical Summary",
                 title_bg=C_BLUE, body_bg=C_WHITE,
                 border_color=C_BORDER, radius=CARD_R)

    COL1_W  = CARD_W * 0.42
    COL2_W  = CARD_W * 0.58
    DIVX    = CARD_X + COL1_W
    tr_y    = cur_y - 7.5*mm - 2*mm

    for i, (lbl, val) in enumerate(TECH_ROWS):
        row_bg = C_SILVER if i % 2 == 0 else C_WHITE
        last   = (i == len(TECH_ROWS) - 1)
        snd_last = (i == len(TECH_ROWS) - 2)
        # Highlight prediction & confidence rows
        if last or snd_last:
            row_bg = diag_bg

        # Row fill (clip to card interior)
        clip_t = min(cur_y - 7.5*mm, tr_y + ROW_H_T)
        clip_b = max(tech_bottom + 0.5, tr_y - 0.5)
        if clip_t > clip_b:
            c.saveState()
            c.setFillColor(row_bg)
            c.rect(CARD_X + 0.5, tr_y - 0.5,
                   CARD_W - 1, min(ROW_H_T, clip_t - clip_b), fill=1, stroke=0)
            c.restoreState()

        # Separator
        draw_horizontal_rule(c, CARD_X + 2*mm, tr_y + ROW_H_T - 0.5*mm,
                             CARD_W - 4*mm, color=C_BORDER, lw=0.3)
        # Vertical divider
        c.saveState()
        c.setStrokeColor(C_BORDER)
        c.setLineWidth(0.4)
        c.line(DIVX, tr_y - 0.5, DIVX, tr_y + ROW_H_T - 0.5)
        c.restoreState()

        val_color = diag_border if (last or snd_last) else C_DARK
        val_font  = "Helvetica-Bold" if (last or snd_last) else "Helvetica"

        draw_text(c, lbl, CARD_X + 5*mm, tr_y + 2.5*mm,
                  font="Helvetica-Bold", size=8, color=C_MID)
        draw_text(c, val, DIVX + 5*mm, tr_y + 2.5*mm,
                  font=val_font, size=8.5, color=val_color)
        tr_y -= ROW_H_T

    cur_y = tech_bottom - 7*mm

    # ── SIGNATURE / VERIFICATION CARD ─────────────────────────────────────
    SIG_H      = 30*mm
    sig_bottom = cur_y - SIG_H
    if sig_bottom < FOOTER_LIMIT:
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        _draw_page2_header(c, PW, PH, CX, rid, gen_time)
        cur_y = PH - 28*mm
        sig_bottom = cur_y - SIG_H

    section_card(c, CARD_X, sig_bottom, CARD_W, SIG_H,
                 "Verification & Signature",
                 title_bg=C_BLUE, body_bg=C_SILVER,
                 border_color=C_BORDER, radius=CARD_R)

    SIG_FIELDS = [
        ("Generated By",  "PNEUMONET AI Engine v1.0"),
        ("Report Status", "AI-Assisted Preliminary Report"),
        ("Verified By",   "Pending Physician Review"),
    ]
    SIG_COL_W = CARD_W / 3
    for i, (slbl, sval) in enumerate(SIG_FIELDS):
        sx = CARD_X + i * SIG_COL_W + SIG_COL_W / 2
        sy = cur_y - 7.5*mm - 7*mm
        draw_text(c, slbl.upper(), sx, sy,
                  font="Helvetica-Bold", size=7, color=C_LIGHT, align="center")
        draw_text(c, sval, sx, sy - 5*mm,
                  font="Helvetica-Bold", size=8.5, color=C_NAVY, align="center")
        # Signature line
        lx = CARD_X + i * SIG_COL_W + 6*mm
        draw_horizontal_rule(c, lx, sig_bottom + 5*mm,
                             SIG_COL_W - 12*mm, color=C_MID, lw=0.8)
        draw_text(c, "Authorised Signature", sx, sig_bottom + 3*mm,
                  font="Helvetica-Oblique", size=6.5, color=C_LIGHT, align="center")
        # Vertical divider between cols
        if i < 2:
            c.saveState()
            c.setStrokeColor(C_BORDER)
            c.setLineWidth(0.5)
            vx = CARD_X + (i+1) * SIG_COL_W
            c.line(vx, sig_bottom + 2, vx, cur_y - 7.5*mm - 2*mm)
            c.restoreState()

    cur_y = sig_bottom - 7*mm

    # ── DISCLAIMER CARD ───────────────────────────────────────────────────
    DISC_TEXT = (
        "MEDICAL DISCLAIMER:  This report has been generated by an artificial intelligence "
        "system and is intended solely for supplementary screening purposes. "
        "It does NOT constitute a professional medical diagnosis and must NOT be used as the "
        "sole basis for any clinical decision. All findings must be reviewed and confirmed by "
        "a qualified radiologist or licensed physician before any treatment is initiated."
    )
    DISC_TW   = CARD_W - 14*mm
    DISC_H    = wrap_text_height(DISC_TEXT, "Helvetica-Oblique", 8, DISC_TW, 4.8*mm) + 14*mm + 7.5*mm
    disc_bottom = cur_y - DISC_H
    if disc_bottom < FOOTER_LIMIT:
        _draw_footer(c, now, rid, p_name)
        c.showPage()
        _draw_page2_header(c, PW, PH, CX, rid, gen_time)
        cur_y = PH - 28*mm
        disc_bottom = cur_y - DISC_H

    section_card(c, CARD_X, disc_bottom, CARD_W, DISC_H,
                 "Medical Disclaimer",
                 title_bg=C_RED_DARK, body_bg=C_RED_BG,
                 border_color=C_RED, radius=CARD_R, lw=1)
    wrap_text(c, DISC_TEXT,
              CARD_X + 7*mm, cur_y - 7.5*mm - 7*mm,
              DISC_TW, font="Helvetica-Oblique", size=8,
              color=C_RED_DARK, line_height=4.8*mm)

    # Final footer
    _draw_footer(c, now, rid, p_name)
    c.save()
    return buf.getvalue()

# ─────────────────────────────────────────────────────────────────────────────
# SHARED HEADER / FOOTER HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def _draw_footer(c, now, rid, p_name):
    PW, PH = A4
    ML, MR = 16*mm, 16*mm
    FOOT_Y  = 10*mm
    CX      = PW / 2

    # Thin rule
    c.saveState()
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.setLineWidth(0.5)
    c.line(ML, FOOT_Y + 4*mm, PW - MR, FOOT_Y + 4*mm)
    c.restoreState()

    draw_text(c, "PNEUMONET  —  AI Diagnostic System  |  For supplementary use only",
              CX, FOOT_Y + 1.5*mm, font="Helvetica", size=7,
              color=colors.HexColor("#94A3B8"), align="center")

def _draw_page2_header(c, PW, PH, CX, rid, gen_time):
    """Compact header for continuation pages."""
    BAR_H = 12*mm
    c.setFillColor(colors.HexColor("#0A1628"))
    c.rect(0, PH - BAR_H, PW, BAR_H, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0D9488"))
    c.rect(0, PH - 1*mm, PW, 1*mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1D4ED8"))
    c.rect(0, PH - BAR_H, PW, 1.5*mm, fill=1, stroke=0)

    draw_text(c, "PNEUMONET", 16*mm, PH - 8*mm,
              font="Helvetica-Bold", size=12, color=colors.HexColor("#FFFFFF"))
    draw_text(c, "Pneumonia Diagnostic Report  (Continued)",
              CX, PH - 8*mm,
              font="Helvetica", size=8.5, color=colors.HexColor("#93C5FD"), align="center")
    draw_text(c, f"Report ID: {rid}  |  {gen_time}",
              PW - 16*mm, PH - 8*mm,
              font="Helvetica", size=7.5, color=colors.HexColor("#94A3B8"), align="right")
