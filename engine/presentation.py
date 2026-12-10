"""
CLIENT PRESENTATION: the client's situation as a PowerPoint (editable) or a PDF, ready to show.

The app prepares a plain dictionary `deck` (already translated, numbers already formatted).
This file only draws it. Same content in both formats:
  1. Cover   2. Key numbers   3. How the assets are split (2 ring charts)   4. Investments
  5. Topics to discuss   6. News that concern the client   7. Sources and warning
"""
import io

INDIGO = (0x2F, 0x3C, 0x96)
INK = (0x1D, 0x23, 0x20)
MUTED = (0x6B, 0x73, 0x6F)
TINTS = [(0xE6, 0xE9, 0xFC), (0xE3, 0xEE, 0xFB), (0xEC, 0xE7, 0xFB)]
PALETTE = ["#3d4fb8", "#d08a3c", "#1d93a6", "#c45f86", "#7656a8", "#7a9a2e", "#2f6db3", "#b8462f"]
FONT = "Calibri"


def short(text, limit=260):
    """Plain text without markdown, cut after the last full sentence that fits."""
    import re
    t = re.sub(r"\*\*|__|`", "", text).replace("\n- ", " ").replace("\n", " ").strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    end = cut.rfind(". ")
    return (cut[:end + 1] if end > 80 else cut.rsplit(" ", 1)[0] + " …").strip()


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# PowerPoint
# ---------------------------------------------------------------------------
def build_pptx(deck: dict) -> bytes:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Emu, Inches, Pt

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    W = prs.slide_width

    def rgb(t):
        return RGBColor(*t)

    def text(slide, x, y, w, h, txt, size=14, bold=False, color=INK, align=None):
        tb = slide.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        lines = txt if isinstance(txt, list) else [txt]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            r = p.add_run()
            r.text = line
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, FONT
            r.font.color.rgb = rgb(color)
            if align:
                p.alignment = align
        return tb

    def box(slide, x, y, w, h, fill, line=None):
        s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        s.adjustments[0] = 0.08
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
        if line:
            s.line.color.rgb = rgb(line)
        else:
            s.line.fill.background()
        s.shadow.inherit = False
        return s

    def header(slide, title):
        band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.12))
        band.fill.solid()
        band.fill.fore_color.rgb = rgb(INDIGO)
        band.line.fill.background()
        text(slide, Inches(0.6), Inches(0.4), Inches(10), Inches(0.7), title, 28, True)
        text(slide, Inches(9.3), Inches(0.5), Inches(3.5), Inches(0.4),
             f'{deck["title"]} · {deck["client_no"]}', 11, False, MUTED, PP_ALIGN.RIGHT)

    L = deck["labels"]

    # 1. Cover
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = rgb(INDIGO)
    bg.line.fill.background()
    text(s, Inches(0.9), Inches(2.3), Inches(11), Inches(0.5), L["cover_kicker"], 16, False, (0xC9, 0xCF, 0xF3))
    text(s, Inches(0.9), Inches(2.9), Inches(11), Inches(1.2), deck["title"], 48, True, (0xFF, 0xFF, 0xFF))
    text(s, Inches(0.9), Inches(4.0), Inches(11), Inches(0.6), deck["subtitle"], 18, False, (0xC9, 0xCF, 0xF3))
    text(s, Inches(0.9), Inches(6.3), Inches(11), Inches(0.5),
         f'{L["client_no"]} {deck["client_no"]} · {deck["date"]}', 12, False, (0xC9, 0xCF, 0xF3))

    # 2. Key numbers
    s = prs.slides.add_slide(blank)
    header(s, L["kpis"])
    n = len(deck["kpis"])
    cols = 4 if n > 4 else n
    cw, ch, gap = Inches(2.85), Inches(1.9), Inches(0.25)
    for i, (lbl, val, sub) in enumerate(deck["kpis"]):
        r, c = divmod(i, cols)
        x, y = Inches(0.6) + c * (cw + gap), Inches(1.6) + r * (ch + gap)
        box(s, x, y, cw, ch, TINTS[i % 3])
        text(s, x + Inches(0.2), y + Inches(0.15), cw - Inches(0.4), Inches(0.5), lbl, 12, False, (0x4F, 0x5A, 0x8F))
        text(s, x + Inches(0.2), y + Inches(0.6), cw - Inches(0.4), Inches(0.7), val, 26, True)
        text(s, x + Inches(0.2), y + Inches(1.3), cw - Inches(0.4), Inches(0.5), sub, 10, False, MUTED)
    if deck.get("kpi_note"):
        text(s, Inches(0.6), Inches(6.6), Inches(12), Inches(0.5), deck["kpi_note"], 10, False, MUTED)

    # 3. Split of the assets: two native (editable) ring charts
    s = prs.slides.add_slide(blank)
    header(s, L["split"])
    for k, (title, items) in enumerate(deck["donuts"][:2]):
        x = Inches(0.6) + k * Inches(6.2)
        text(s, x, Inches(1.4), Inches(5.8), Inches(0.5), title, 16, True)
        data = CategoryChartData()
        data.categories = [name for name, _ in items]
        data.add_series(title, [v for _, v in items])
        gf = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, x, Inches(1.9), Inches(5.8), Inches(4.8), data)
        chart = gf.chart
        chart.has_title = False
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.RIGHT
        chart.legend.include_in_layout = False
        chart.legend.font.size, chart.legend.font.name = Pt(11), FONT
        plot = chart.plots[0]
        plot.has_data_labels = True
        plot.data_labels.number_format = "0%"
        plot.data_labels.number_format_is_linked = False
        plot.data_labels.show_percentage, plot.data_labels.show_value = True, False
        plot.data_labels.font.size, plot.data_labels.font.color.rgb = Pt(10), rgb((0xFF, 0xFF, 0xFF))
        for j, point in enumerate(plot.series[0].points):
            point.format.fill.solid()
            point.format.fill.fore_color.rgb = rgb(_hex(PALETTE[j % len(PALETTE)]))
            point.format.line.color.rgb = rgb((0xFF, 0xFF, 0xFF))

    # 4. Investments table
    s = prs.slides.add_slide(blank)
    header(s, L["positions"])
    head, rows = deck["positions"]
    rows = rows[:12]
    tbl = s.shapes.add_table(len(rows) + 1, len(head), Inches(0.6), Inches(1.5), Inches(12.1),
                             Inches(0.4) * (len(rows) + 1)).table
    for j, h in enumerate(head):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb(INDIGO)
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = str(v)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb((0xFF, 0xFF, 0xFF) if i % 2 else (0xF6, 0xF7, 0xFC))
    for r in tbl.rows:
        for cell in r.cells:
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size, run.font.name = Pt(11), FONT
            cell.margin_top = cell.margin_bottom = Emu(30000)
    for p in [tbl.cell(0, j).text_frame.paragraphs[0] for j in range(len(head))]:
        for run in p.runs:
            run.font.bold, run.font.color.rgb = True, rgb((0xFF, 0xFF, 0xFF))
    text(s, Inches(0.6), Inches(6.8), Inches(12), Inches(0.4), deck["positions_note"], 10, False, MUTED)

    # 5. Topics to discuss
    s = prs.slides.add_slide(blank)
    header(s, L["topics"])
    for i, (prio, title, why, discuss) in enumerate(deck["topics"][:4]):
        why, discuss = short(why, 200), short(discuss, 230)
        y = Inches(1.45) + i * Inches(1.4)
        box(s, Inches(0.6), y, Inches(12.1), Inches(1.25), (0xFF, 0xFF, 0xFF), (0xE7, 0xE9, 0xF2))
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), y, Inches(0.08), Inches(1.25))
        bar.fill.solid()
        bar.fill.fore_color.rgb = rgb({"high": (0xE0, 0x70, 0x5F), "medium": (0xE3, 0xA9, 0x3B)}.get(prio[0], (0x5F, 0xB4, 0x89)))
        bar.line.fill.background()
        text(s, Inches(0.9), y + Inches(0.1), Inches(11.5), Inches(0.45), f"{title}  ·  {prio[1]}", 16, True)
        text(s, Inches(0.9), y + Inches(0.55), Inches(5.6), Inches(0.7), why, 11, False, MUTED)
        text(s, Inches(6.8), y + Inches(0.55), Inches(5.8), Inches(0.7), discuss, 11, False, INK)

    # 6. News
    if deck["news"]:
        s = prs.slides.add_slide(blank)
        header(s, L["news"])
        for i, (date, title, why) in enumerate(deck["news"][:5]):
            y = Inches(1.45) + i * Inches(1.08)
            text(s, Inches(0.6), y, Inches(1.6), Inches(0.4), date, 11, False, MUTED)
            text(s, Inches(2.2), y, Inches(10.5), Inches(0.45), title, 15, True)
            text(s, Inches(2.2), y + Inches(0.42), Inches(10.5), Inches(0.5), why, 11, False, (0x4F, 0x5A, 0x8F))

    # 7. Sources and warning
    s = prs.slides.add_slide(blank)
    header(s, L["sources"])
    text(s, Inches(0.6), Inches(1.5), Inches(12), Inches(5), deck["sources_lines"], 12, False, INK)

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


# ---------------------------------------------------------------------------
# PDF (same content)
# ---------------------------------------------------------------------------
def build_pdf(deck: dict) -> bytes:
    from reportlab.graphics.charts.piecharts import Pie
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    ind = colors.Color(*[c / 255 for c in INDIGO])
    muted = colors.Color(*[c / 255 for c in MUTED])
    H = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=colors.Color(*[c / 255 for c in INK]),
                       spaceAfter=8)
    B = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13)
    S = ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11, textColor=muted)
    BIG = ParagraphStyle("big", fontName="Helvetica-Bold", fontSize=16, leading=19)
    L = deck["labels"]

    def esc(t):
        return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def on_page(canvas, doc):
        canvas.setFillColor(ind)
        canvas.rect(0, doc.pagesize[1] - 4 * mm, doc.pagesize[0], 4 * mm, fill=1, stroke=0)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(muted)
        canvas.drawRightString(doc.pagesize[0] - 15 * mm, 8 * mm,
                               f'{deck["title"]} · {L["client_no"]} {deck["client_no"]} · {deck["date"]} · {doc.page}')

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm, title=deck["title"])
    st = []
    # 1. Cover
    st += [Spacer(1, 40 * mm), Paragraph(esc(L["cover_kicker"]), S),
           Paragraph(esc(deck["title"]), ParagraphStyle("c", parent=H, fontSize=34, leading=40, textColor=ind)),
           Paragraph(esc(deck["subtitle"]), B), Spacer(1, 6 * mm),
           Paragraph(esc(f'{L["client_no"]} {deck["client_no"]} · {deck["date"]}'), S), PageBreak()]
    # 2. Key numbers
    cells = [[Paragraph(esc(l), S), Paragraph(esc(v), BIG), Paragraph(esc(sb), S)] for l, v, sb in deck["kpis"]]
    grid = [cells[i:i + 4] for i in range(0, len(cells), 4)]
    grid = [[Table([[c] for c in cell], colWidths=[60 * mm]) for cell in row] + [""] * (4 - len(row)) for row in grid]
    t = Table(grid, colWidths=[64 * mm] * 4, rowHeights=[30 * mm] * len(grid))
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6)]
    for r in range(len(grid)):
        for c in range(4):
            if grid[r][c] != "":
                style.append(("BACKGROUND", (c, r), (c, r), colors.Color(*[x / 255 for x in TINTS[(r * 4 + c) % 3]])))
    t.setStyle(TableStyle(style))
    st += [Paragraph(esc(L["kpis"]), H), t]
    if deck.get("kpi_note"):
        st += [Spacer(1, 3 * mm), Paragraph(esc(deck["kpi_note"]), S)]
    st.append(PageBreak())
    # 3. Split: two pies with legends
    st.append(Paragraph(esc(L["split"]), H))
    drawings = []
    for title, items in deck["donuts"][:2]:
        d = Drawing(120 * mm, 95 * mm)
        d.add(String(0, 88 * mm, title, fontName="Helvetica-Bold", fontSize=11))
        pie = Pie()
        pie.x, pie.y, pie.width, pie.height = 5 * mm, 10 * mm, 60 * mm, 60 * mm
        pie.data = [v for _, v in items]
        pie.labels = None
        pie.innerRadiusFraction = 0.55
        pie.slices.strokeColor, pie.slices.strokeWidth = colors.white, 1.5
        tot = sum(pie.data) or 1
        for j in range(len(items)):
            pie.slices[j].fillColor = colors.HexColor(PALETTE[j % len(PALETTE)])
        d.add(pie)
        for j, (name, v) in enumerate(items):
            y = 70 * mm - j * 6 * mm
            from reportlab.graphics.shapes import Rect
            d.add(Rect(72 * mm, y, 3 * mm, 3 * mm, fillColor=colors.HexColor(PALETTE[j % len(PALETTE)]), strokeColor=None))
            d.add(String(77 * mm, y + 0.3 * mm, f"{name}  {v / tot * 100:.0f} %", fontName="Helvetica", fontSize=8.5))
        drawings.append(d)
    st += [Table([drawings], colWidths=[130 * mm, 130 * mm]), PageBreak()]
    # 4. Investments
    head, rows = deck["positions"]
    tt = Table([[Paragraph(f"<b>{esc(h)}</b>", ParagraphStyle("th", parent=S, textColor=colors.white)) for h in head]]
               + [[Paragraph(esc(v), B) for v in r] for r in rows[:14]], repeatRows=1)
    tt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ind),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(.965, .969, .988)]),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    st += [Paragraph(esc(L["positions"]), H), tt, Spacer(1, 3 * mm), Paragraph(esc(deck["positions_note"]), S), PageBreak()]
    # 5. Topics
    st.append(Paragraph(esc(L["topics"]), H))
    for prio, title, why, discuss in deck["topics"][:5]:
        why, discuss = short(why, 300), short(discuss, 400)
        st += [Paragraph(f"<b>{esc(title)}</b>  <font color='#6b736f'>· {esc(prio[1])}</font>", B),
               Table([[Paragraph(esc(why), S), Paragraph(esc(discuss), B)]], colWidths=[125 * mm, 135 * mm],
                     style=[("VALIGN", (0, 0), (-1, -1), "TOP")]),
               Spacer(1, 3 * mm)]
    # 6. News
    if deck["news"]:
        st += [PageBreak(), Paragraph(esc(L["news"]), H)]
        for date, title, why in deck["news"][:6]:
            st += [Paragraph(f"<font color='#6b736f'>{esc(date)}</font>  <b>{esc(title)}</b>", B),
                   Paragraph(esc(why), S), Spacer(1, 2.5 * mm)]
    # 7. Sources
    st += [PageBreak(), Paragraph(esc(L["sources"]), H)] + [Paragraph(esc(x), B) for x in deck["sources_lines"]]
    doc.build(st, onFirstPage=on_page, onLaterPages=on_page)
    return buf.getvalue()
