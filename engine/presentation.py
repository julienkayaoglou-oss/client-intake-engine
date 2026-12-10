"""
CLIENT PRESENTATION: the client's situation as a PowerPoint (editable) or a PDF, ready to show.

Simple on purpose: one idea per slide, big numbers, few words.
  1. Cover   2. At a glance (3 big numbers)   3. Where the money is (one ring chart)
  4. Main investments (bars)   5. Three topics for the meeting   6. News   7. Good to know

The app prepares a plain dictionary `deck` (already translated, numbers already formatted).
This file only draws it. The SAME description makes both files: each slide is described once with
simple shapes (box, text, ring chart), then drawn by a PowerPoint painter or a PDF painter.
So the PDF looks exactly like the slides.
"""
import io
import re

INDIGO = (0x2F, 0x3C, 0x96)
INK = (0x1D, 0x23, 0x20)
MUTED = (0x6B, 0x73, 0x6F)
SOFT = (0xC9, 0xCF, 0xF3)
WHITE = (0xFF, 0xFF, 0xFF)
LINE = (0xE7, 0xE9, 0xF2)
TRACK = (0xEE, 0xF0, 0xF8)
TINTS = [(0xE6, 0xE9, 0xFC), (0xE3, 0xEE, 0xFB), (0xEC, 0xE7, 0xFB)]
LABEL = (0x4F, 0x5A, 0x8F)
PALETTE = ["#3d4fb8", "#d08a3c", "#1d93a6", "#c45f86", "#7656a8", "#7a9a2e", "#2f6db3", "#b8462f"]
PRIO = {"high": (0xE0, 0x70, 0x5F), "medium": (0xE3, 0xA9, 0x3B), "low": (0x5F, 0xB4, 0x89)}
W, H = 13.333, 7.5   # slide size in inches (16:9)


def short(text, limit=120):
    """Plain text without markdown, cut after the last full sentence that fits (or the last word)."""
    t = re.sub(r"\*\*|__|`", "", text).replace("\n- ", " ").replace("\n", " ").strip()
    t = t.replace(" €", "\u00a0€").replace(" %", "\u00a0%")
    if len(t) <= limit:
        return t
    cut = t[:limit]
    end = cut.rfind(". ")
    return (cut[:end + 1] if end > limit * 0.45 else cut.rsplit(" ", 1)[0] + " …").strip()


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# The slides, described once (x, y, w, h in inches from the top-left corner)
# ---------------------------------------------------------------------------
def _slides(deck):
    L = deck["labels"]
    foot = f'{deck["title"]} · {L["client_no"]} {deck["client_no"]} · {deck["date"]}'
    slides = []

    def page(title, kicker=None):
        s = [("rect", 0, 0, W, 0.14, INDIGO, 0),
             ("text", 0.7, 0.55, 11.5, 0.8, title, 30, True, INK, "left")]
        if kicker:
            s.append(("text", 0.7, 1.3, 11.5, 0.5, kicker, 15, False, MUTED, "left"))
        s.append(("text", 0.7, 6.95, 11.9, 0.3, foot, 10, False, MUTED, "right"))
        return s

    # 1. Cover
    slides.append([("rect", 0, 0, W, H, INDIGO, 0),
                   ("text", 1.0, 2.35, 11, 0.5, L["cover_kicker"].upper(), 14, True, SOFT, "left"),
                   ("text", 1.0, 2.9, 11, 1.2, deck["title"], 54, True, WHITE, "left"),
                   ("text", 1.0, 4.15, 11, 0.6, deck["subtitle"], 20, False, SOFT, "left"),
                   ("text", 1.0, 6.5, 11, 0.4, f'{L["client_no"]} {deck["client_no"]} · {deck["date"]}', 12, False, SOFT, "left")])

    # 2. At a glance: three big numbers
    s = page(L["glance"], deck.get("glance_note"))
    cw, gap = 3.85, 0.3
    for i, (lbl, val, sub) in enumerate(deck["hero"][:3]):
        x = 0.7 + i * (cw + gap)
        s += [("rect", x, 2.2, cw, 3.2, TINTS[i % 3], 0.12),
              ("text", x + 0.35, 2.5, cw - 0.7, 0.5, lbl, 16, False, LABEL, "left"),
              ("text", x + 0.35, 3.3, cw - 0.7, 1.0, val, 40, True, INK, "left"),
              ("text", x + 0.35, 4.5, cw - 0.7, 0.7, sub, 13, False, MUTED, "left")]
    slides.append(s)

    # 3. Where the money is: one ring chart + a big legend with € and %
    title, items = deck["donut"]
    s = page(L["split"], title)
    tot = sum(v for _, _, v in items) or 1
    s.append(("donut", 0.9, 2.0, 4.6, 4.6, [v for _, _, v in items], [n for n, _, _ in items]))
    for j, (name, money_txt, v) in enumerate(items[:7]):
        y = 2.15 + j * 0.62
        s += [("rect", 6.4, y + 0.08, 0.26, 0.26, _hex(PALETTE[j % len(PALETTE)]), 0.05),
              ("text", 6.85, y, 3.6, 0.5, name, 16, False, INK, "left"),
              ("text", 10.1, y, 1.5, 0.5, money_txt, 16, False, MUTED, "right"),
              ("text", 11.6, y, 1.0, 0.5, f"{v / tot * 100:.0f} %", 16, True, INK, "right")]
    slides.append(s)

    # 4. Main investments: horizontal bars, biggest first
    s = page(L["top"], deck.get("top_note"))
    rows = deck["top"][:6]
    biggest = max((w for _, _, w in rows), default=1) or 1
    for i, (name, money_txt, w) in enumerate(rows):
        y = 2.1 + i * 0.75
        s += [("text", 0.7, y, 4.2, 0.5, name, 16, False, INK, "left"),
              ("rect", 5.0, y + 0.02, 5.6, 0.32, TRACK, 0.05),
              ("rect", 5.0, y + 0.02, max(5.6 * w / biggest, 0.06), 0.32, _hex(PALETTE[0]), 0.05),
              ("text", 10.75, y, 1.0, 0.5, f"{w * 100:.0f} %", 16, True, INK, "right"),
              ("text", 11.75, y + 0.03, 0.9, 0.5, money_txt, 12, False, MUTED, "right")]
    slides.append(s)

    # 4b. Track record: what past purchases are worth today (only if the client has some)
    tr = deck.get("track")
    if tr:
        s = page(tr["title"], tr["kicker"])
        for i, (lbl, val, sub) in enumerate(tr["hero"][:3]):
            x = 0.7 + i * (cw + gap)
            s += [("rect", x, 1.95, cw, 1.55, TINTS[i % 3], 0.12),
                  ("text", x + 0.3, 2.1, cw - 0.6, 0.4, lbl, 13, False, LABEL, "left"),
                  ("text", x + 0.3, 2.5, cw - 0.6, 0.6, val, 26, True, INK, "left"),
                  ("text", x + 0.3, 3.05, cw - 0.6, 0.4, sub, 11, False, MUTED, "left")]
        top = max((w for *_, w in tr["rows"]), default=1) or 1
        for i, (name, when, value_txt, pct_txt, w) in enumerate(tr["rows"][:5]):
            y = 3.85 + i * 0.58
            s += [("text", 0.7, y, 3.3, 0.45, name, 15, False, INK, "left"),
                  ("text", 4.0, y + 0.03, 1.6, 0.45, when, 11, False, MUTED, "left"),
                  ("rect", 5.7, y + 0.06, 4.6, 0.28, TRACK, 0.05),
                  ("rect", 5.7, y + 0.06, max(4.6 * w / top, 0.06), 0.28, _hex(PALETTE[0]), 0.05),
                  ("text", 10.4, y, 1.15, 0.45, pct_txt, 14, True, INK, "right"),
                  ("text", 11.55, y + 0.03, 1.1, 0.45, value_txt, 11, False, MUTED, "right")]
        slides.append(s)

    # 5. Three topics for the meeting
    s = page(L["topics"])
    for i, (prio, title_, line) in enumerate(deck["topics"][:3]):
        x = 0.7 + i * (cw + gap)
        s += [("rect", x, 1.7, cw, 4.6, WHITE, 0.12, LINE),
              ("rect", x + 0.35, 1.7, 1.0, 0.1, PRIO.get(prio[0], PRIO["low"]), 0),
              ("text", x + 0.35, 2.05, 1.0, 0.8, str(i + 1), 36, True, INDIGO, "left"),
              ("text", x + 0.35, 2.95, cw - 0.7, 0.4, prio[1].upper(), 11, True, MUTED, "left"),
              ("text", x + 0.35, 3.35, cw - 0.7, 1.1, title_, 19, True, INK, "left"),
              ("text", x + 0.35, 4.55, cw - 0.7, 1.6, line, 13, False, MUTED, "left")]
    slides.append(s)

    # 6. News that concern the client
    if deck["news"]:
        s = page(L["news"])
        for i, (date, title_, why) in enumerate(deck["news"][:3]):
            y = 1.75 + i * 1.6
            s += [("rect", 0.7, y, 11.9, 1.4, (0xF6, 0xF7, 0xFC), 0.1),
                  ("text", 1.0, y + 0.22, 1.7, 0.4, date, 12, False, MUTED, "left"),
                  ("text", 2.8, y + 0.18, 9.6, 0.5, title_, 17, True, INK, "left"),
                  ("text", 2.8, y + 0.72, 9.6, 0.6, why, 13, False, LABEL, "left")]
        slides.append(s)

    # 7. Good to know
    s = page(L["sources"])
    for i, line in enumerate(deck["sources_lines"][:5]):
        y = 1.8 + i * 0.85
        s += [("rect", 0.7, y + 0.1, 0.12, 0.12, INDIGO, 0.02),
              ("text", 1.05, y, 11.4, 0.7, line, 15, False, INK, "left")]
    slides.append(s)
    return slides


# ---------------------------------------------------------------------------
# PowerPoint painter
# ---------------------------------------------------------------------------
def build_pptx(deck: dict) -> bytes:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    blank = prs.slide_layouts[6]
    align = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT}

    for spec in _slides(deck):
        sl = prs.slides.add_slide(blank)
        for item in spec:
            kind = item[0]
            if kind == "rect":
                _, x, y, w, h, fill, radius, *border = item
                shape = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                            Inches(x), Inches(y), Inches(w), Inches(h))
                if radius:
                    shape.adjustments[0] = min(radius / min(w, h), 0.5)
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor(*fill)
                if border:
                    shape.line.color.rgb = RGBColor(*border[0])
                else:
                    shape.line.fill.background()
                shape.shadow.inherit = False
            elif kind == "text":
                _, x, y, w, h, txt, size, bold, color, al = item
                tf = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
                tf.word_wrap = True
                tf.vertical_anchor = MSO_ANCHOR.TOP
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                p = tf.paragraphs[0]
                p.alignment = align[al]
                r = p.add_run()
                r.text = txt
                r.font.size, r.font.bold, r.font.name = Pt(size), bold, "Calibri"
                r.font.color.rgb = RGBColor(*color)
            elif kind == "donut":
                _, x, y, w, h, values, names = item
                data = CategoryChartData()
                data.categories = names
                data.add_series("", values)
                chart = sl.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
                chart.has_title = False
                chart.has_legend = False
                for j, point in enumerate(chart.plots[0].series[0].points):
                    point.format.fill.solid()
                    point.format.fill.fore_color.rgb = RGBColor(*_hex(PALETTE[j % len(PALETTE)]))
                    point.format.line.color.rgb = RGBColor(*WHITE)
    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


# ---------------------------------------------------------------------------
# PDF painter (same slides, 16:9 pages)
# ---------------------------------------------------------------------------
def build_pdf(deck: dict) -> bytes:
    from reportlab.graphics import renderPDF
    from reportlab.graphics.charts.piecharts import Pie
    from reportlab.graphics.shapes import Drawing
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas as pdfcanvas
    from reportlab.platypus import Paragraph

    def col(t):
        return colors.Color(*[c / 255 for c in t])

    def esc(t):
        return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    buf = io.BytesIO()
    cv = pdfcanvas.Canvas(buf, pagesize=(W * inch, H * inch))
    cv.setTitle(deck["title"])
    for spec in _slides(deck):
        for item in spec:
            kind = item[0]
            if kind == "rect":
                _, x, y, w, h, fill, radius, *border = item
                cv.setFillColor(col(fill))
                if border:
                    cv.setStrokeColor(col(border[0]))
                    cv.setLineWidth(1)
                stroke = 1 if border else 0
                yy = (H - y - h) * inch
                if radius:
                    cv.roundRect(x * inch, yy, w * inch, h * inch, radius * inch, fill=1, stroke=stroke)
                else:
                    cv.rect(x * inch, yy, w * inch, h * inch, fill=1, stroke=stroke)
            elif kind == "text":
                _, x, y, w, h, txt, size, bold, color, al = item
                style = ParagraphStyle("t", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                                       leading=size * 1.2, textColor=col(color), alignment=2 if al == "right" else 0)
                p = Paragraph(esc(txt), style)
                _, ph = p.wrap(w * inch, h * inch * 3)
                p.drawOn(cv, x * inch, (H - y) * inch - ph)
            elif kind == "donut":
                _, x, y, w, h, values, _names = item
                d = Drawing(w * inch, h * inch)
                pie = Pie()
                pie.x, pie.y, pie.width, pie.height = 0, 0, w * inch, h * inch
                pie.data = values or [1]
                pie.labels = None
                pie.innerRadiusFraction = 0.55
                pie.slices.strokeColor, pie.slices.strokeWidth = colors.white, 2
                for j in range(len(pie.data)):
                    pie.slices[j].fillColor = colors.HexColor(PALETTE[j % len(PALETTE)])
                d.add(pie)
                renderPDF.draw(d, cv, x * inch, (H - y - h) * inch)
        cv.showPage()
    cv.save()
    return buf.getvalue()
