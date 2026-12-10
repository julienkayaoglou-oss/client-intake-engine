"""
SUITABILITY REPORT (rapport d'adéquation), MiFID II art. 25(6): after advice, the bank gives the client a written
report saying why the advice fits the client's profile. This file writes a DRAFT the advisor completes and signs.

Content: client, investor profile (answers and result), situation, adequacy of the portfolio, topics discussed,
costs, warnings. Same numbers as the app.
"""
import io
from datetime import date

from .suitability import PROFILES, QUESTIONS

T = {
    "title": {"en": "Suitability report", "fr": "Rapport d'adéquation", "de": "Geeignetheitserklärung"},
    "draft": {"en": "DRAFT to complete and sign by the advisor", "fr": "BROUILLON à compléter et signer par le conseiller",
              "de": "ENTWURF, vom Berater zu ergänzen und zu unterschreiben"},
    "client": {"en": "Client", "fr": "Client", "de": "Kunde"},
    "no": {"en": "Client no.", "fr": "N° client", "de": "Kunden-Nr."},
    "date": {"en": "Date", "fr": "Date", "de": "Datum"},
    "s1": {"en": "1. Investor profile", "fr": "1. Profil investisseur", "de": "1. Anlegerprofil"},
    "result": {"en": "Result", "fr": "Résultat", "de": "Ergebnis"},
    "known": {"en": "Products known (invested since)", "fr": "Produits connus (investit depuis)",
              "de": "Bekannte Produkte (investiert seit)"},
    "quiz": {"en": "Knowledge test", "fr": "Test de connaissances", "de": "Wissenstest"},
    "quiz_v": {"en": "{r} of {n} right", "fr": "{r} sur {n} justes", "de": "{r} von {n} richtig"},
    "goals": {"en": "Goals (years)", "fr": "Objectifs (années)", "de": "Ziele (Jahre)"},
    "contra": {"en": "To clear up with the client", "fr": "À clarifier avec le client", "de": "Mit dem Kunden zu klären"},
    "max": {"en": "highest risk allowed {m} on 7", "fr": "risque maximum autorisé {m} sur 7", "de": "höchstes erlaubtes Risiko {m} von 7"},
    "s2": {"en": "2. Situation", "fr": "2. Situation", "de": "2. Situation"},
    "net": {"en": "Net wealth", "fr": "Patrimoine net", "de": "Nettovermögen"},
    "fin": {"en": "Financial assets", "fr": "Patrimoine financier", "de": "Finanzvermögen"},
    "inc": {"en": "Net income per month", "fr": "Revenus nets par mois", "de": "Nettoeinkommen pro Monat"},
    "s3": {"en": "3. Does the portfolio fit the profile?", "fr": "3. Le portefeuille correspond-il au profil ?",
           "de": "3. Passt das Portfolio zum Profil?"},
    "avg": {"en": "Average risk {a} on 7. Above the profile: {p} of the financial assets. Result: {r}.",
            "fr": "Risque moyen {a} sur 7. Au-dessus du profil : {p} du patrimoine financier. Résultat : {r}.",
            "de": "Durchschnittsrisiko {a} von 7. Über dem Profil: {p} des Finanzvermögens. Ergebnis: {r}."},
    "ok": {"en": "fits", "fr": "conforme", "de": "passend"},
    "ko": {"en": "to review", "fr": "à revoir", "de": "zu prüfen"},
    "above": {"en": "Lines above the profile", "fr": "Lignes au-dessus du profil", "de": "Positionen über dem Profil"},
    "s4": {"en": "4. Topics discussed", "fr": "4. Sujets abordés", "de": "4. Besprochene Themen"},
    "s5": {"en": "5. Costs", "fr": "5. Coûts", "de": "5. Kosten"},
    "costs": {"en": "Estimated fees: {y} per year ({a} of the invested amount), about {t} over 10 years.",
              "fr": "Frais estimés : {y} par an ({a} du montant investi), environ {t} sur 10 ans.",
              "de": "Geschätzte Kosten: {y} pro Jahr ({a} des investierten Betrags), etwa {t} über 10 Jahre."},
    "s6": {"en": "6. Recommendation and why it fits", "fr": "6. Recommandation et justification", "de": "6. Empfehlung und Begründung"},
    "fill": {"en": "To be written by the advisor: what is recommended, and why it fits the profile, the goals and the situation above.",
             "fr": "À rédiger par le conseiller : ce qui est recommandé, et pourquoi cela correspond au profil, aux objectifs et à la situation ci-dessus.",
             "de": "Vom Berater auszufüllen: was empfohlen wird und warum es zu Profil, Zielen und Situation passt."},
    "warn": {"en": "Risk levels are estimated by type when the key information document is not known. Past performance does not "
                   "predict future performance. Tax amounts are estimates. Fake data: demonstration only.",
             "fr": "Les niveaux de risque sont estimés par type quand le document d'informations clés n'est pas connu. Les performances "
                   "passées ne préjugent pas des performances futures. Les montants fiscaux sont des estimations. Données fictives : démonstration.",
             "de": "Risikostufen werden nach Art geschätzt, wenn das Basisinformationsblatt fehlt. Frühere Wertentwicklungen sind kein "
                   "Indikator für die Zukunft. Steuerbeträge sind Schätzungen. Fiktive Daten: nur Demo."},
    "sign": {"en": "Advisor signature", "fr": "Signature du conseiller", "de": "Unterschrift Berater"},
    "sign2": {"en": "Client signature", "fr": "Signature du client", "de": "Unterschrift Kunde"},
    "law": {"en": "MiFID II Directive 2014/65/EU art. 25; ESMA guidelines on suitability (ESMA35-43-3172).",
            "fr": "Directive MiFID II 2014/65/UE art. 25 ; orientations de l'ESMA sur l'adéquation (ESMA35-43-3172).",
            "de": "MiFID-II-Richtlinie 2014/65/EU Art. 25; ESMA-Leitlinien zur Geeignetheit (ESMA35-43-3172)."},
}


def suitability_pdf(d: dict) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    from .i18n import money, pct

    lang = d["lang"]
    ind = colors.HexColor("#2f3c96")
    muted = colors.HexColor("#6b736f")
    H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=ind)
    H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=10, spaceAfter=4)
    B = ParagraphStyle("b", fontName="Helvetica", fontSize=9.5, leading=13)
    S = ParagraphStyle("s", fontName="Helvetica", fontSize=8, leading=10.5, textColor=muted)

    def esc(t):
        return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("**", "")

    def tx(k, **kw):
        return T[k][lang].format(**kw) if kw else T[k][lang]

    def grid(rows, widths):
        t = Table([[Paragraph(esc(c), B) for c in r] for r in rows], colWidths=widths)
        t.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f6f7fc")]),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 5)]))
        return t

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=tx("title"))
    today = date.today().strftime("%d/%m/%Y") if lang != "en" else date.today().isoformat()
    p, a = d["profile"], d["adequacy"]
    dec = "," if lang != "en" else "."
    st = [Paragraph(esc(tx("title")), H1), Paragraph(esc(tx("draft")), S), Spacer(1, 4 * mm),
          grid([[tx("client"), f'{d["title"]} ({", ".join(d["people"])})'], [tx("no"), d["client_no"]], [tx("date"), today]],
               [45 * mm, 129 * mm]),
          Paragraph(esc(tx("s1")), H2)]
    from .suitability import FAMILIES, GOALS, YEARS
    ans = d["answers"]
    rows = [[q["q"][lang], q["a"][lang][min(ans.get(k, 0), len(q["a"][lang]) - 1)]] for k, q in QUESTIONS.items()]
    labels = {k: lbl[lang] for k, lbl, _ in FAMILIES}
    known = [f'{labels.get(x["family"], x["family"])} ({YEARS[lang][x["years"]].lower()})'
             for x in ans.get("products", []) if x.get("knows")]
    if known:
        rows.append([tx("known"), ", ".join(known)])
    kn = p.get("knowledge", {})
    if kn.get("n"):
        rows.append([tx("quiz"), tx("quiz_v", r=kn["right"], n=kn["n"])])
    if ans.get("goals"):
        rows.append([tx("goals"), ", ".join(f'{GOALS.get(g["kind"], {}).get(lang, g["kind"])} ({g["horizon"]})'
                                             for g in ans["goals"])])
    if d.get("contradictions"):
        rows.append([tx("contra"), " ".join(d["contradictions"])])
    rows.append([f'<b>{tx("result")}</b>', f'<b>{PROFILES[p["level"]][lang]}</b>, {tx("max", m=p["max_sri"])}'])
    t = Table([[Paragraph(c if "<b>" in c else esc(c), B) for c in r] for r in rows], colWidths=[100 * mm, 74 * mm])
    t.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f6f7fc")]),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEABOVE", (0, -1), (-1, -1), 0.6, ind)]))
    st += [t, Paragraph(esc(tx("s2")), H2),
           grid([[tx("net"), money(d["net"], lang)], [tx("fin"), money(d["financial"], lang)]]
                + ([[tx("inc"), money(d["income"], lang)]] if d.get("income") else []), [100 * mm, 74 * mm]),
           Paragraph(esc(tx("s3")), H2),
           Paragraph(esc(tx("avg", a=f'{a["avg"]:.1f}'.replace(".", dec), p=pct(a["above_share"], lang),
                            r=tx("ok") if a["fits"] else tx("ko"))), B)]
    if a["above"]:
        st += [Spacer(1, 2 * mm), Paragraph(esc(tx("above")), S),
               grid([[r["name"], money(r["value"], lang), f'{r["sri"]}/7'] for r in a["above"]], [110 * mm, 40 * mm, 24 * mm])]
    st.append(Paragraph(esc(tx("s4")), H2))
    for title, talk in d["flags"]:
        st += [Paragraph(f"<b>{esc(title)}</b>", B), Paragraph(esc(talk.split("\n")[0]), S), Spacer(1, 1.5 * mm)]
    f = d["fees"]
    st += [Paragraph(esc(tx("s5")), H2),
           Paragraph(esc(tx("costs", y=money(f["per_year"], lang), a=pct(f["avg"], lang, 2), t=money(f["cost_10y"], lang))), B),
           Paragraph(esc(tx("s6")), H2), Paragraph(esc(tx("fill")), S)]
    box = Table([[""]], colWidths=[174 * mm], rowHeights=[30 * mm])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#c9cff3"))]))
    sig = Table([[tx("sign"), "", tx("sign2")], ["", "", ""]], colWidths=[80 * mm, 14 * mm, 80 * mm],
                rowHeights=[6 * mm, 18 * mm])
    sig.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica", 8.5), ("TEXTCOLOR", (0, 0), (-1, 0), muted),
                             ("LINEBELOW", (0, 1), (0, 1), 0.5, muted), ("LINEBELOW", (2, 1), (2, 1), 0.5, muted)]))
    st += [Spacer(1, 2 * mm), box, Spacer(1, 6 * mm), sig, Spacer(1, 6 * mm), Paragraph(esc(tx("warn")), S),
           Paragraph(esc(tx("law")), S)]
    doc.build(st)
    return buf.getvalue()
