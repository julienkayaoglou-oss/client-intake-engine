"""
STEP 5: The AI writes the first meeting brief.

The AI now receives only clean, checked facts: the numbers, the math checks,
and the flags from the rules. Its job is only WRITING: turn the facts into a
clear one-page note for the advisor. It must not invent numbers or new advice.
"""
import json
from dataclasses import asdict

import anthropic

from .extractor import MODEL
from .rules import Flag
from .schema import ClientFile
from .validator import Check

SYSTEM_PROMPT = """You assist a private banking advisor in France / Luxembourg. You write a one-page
"first meeting brief" in Markdown before the advisor meets a new client.

Use ONLY the facts given. Do not invent numbers. Do not add advice beyond the flags given.
If a data check failed, say clearly which number must be confirmed with the client.

Structure:
# First meeting brief: <client names>
## Client snapshot (3-4 short bullets: family, work and countries, income, assets)
## Key numbers (a small table)
## Topics to discuss (one short paragraph per flag, highest priority first)
## Questions to ask (5-7 open questions)
## Data to confirm (failed checks, or "All checks passed")

Under 500 words. Clear, professional, simple sentences. End with:
"Prepared automatically from client documents. For advisor use only; not investment advice."
"""


def write_brief(client: ClientFile, checks: list[Check], flags: list[Flag], language: str = "English") -> str:
    facts = {
        "client": client.model_dump(),
        "data_checks": [asdict(c) for c in checks],
        "flags": [asdict(f) for f in flags],
    }
    response = anthropic.Anthropic().beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Write the brief in {language} from these facts:\n\n"
                   + json.dumps(facts, indent=2, ensure_ascii=False)}],
        output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The AI declined to write the brief.")
    return "".join(b.text for b in response.content if b.type == "text")


# ---------------------------------------------------------------------------
# QUICK BRIEF (no AI, free): a fixed template filled with the numbers and flags.
# Less natural than the AI brief, but it works without an API key.
# ---------------------------------------------------------------------------
QUICK = {
    "en": {"title": "First meeting brief (quick version): {names}", "snapshot": "Client snapshot",
           "numbers": "Key numbers", "topics": "Topics to discuss", "checks": "Data to confirm",
           "ok": "All checks passed.", "item": "Item", "amount": "Amount",
           "assets": "Total assets", "imposable": "Taxable income", "rfr": "Reference income (RFR)",
           "tax": "Income tax (net)", "per": "Unused PER room", "high": "high", "medium": "medium", "low": "low",
           "people": "{n} person(s), {kids} children, {parts} tax parts.",
           "footer": "Quick brief made from a template, without AI. For advisor use only; not investment advice."},
    "fr": {"title": "Note de premier rendez-vous (version rapide) : {names}", "snapshot": "Le client en bref",
           "numbers": "Chiffres clés", "topics": "Sujets à aborder", "checks": "Données à confirmer",
           "ok": "Tous les contrôles sont validés.", "item": "Élément", "amount": "Montant",
           "assets": "Patrimoine total", "imposable": "Revenu imposable", "rfr": "Revenu fiscal de référence",
           "tax": "Impôt sur le revenu net", "per": "Plafond PER non utilisé", "high": "priorité haute",
           "medium": "priorité moyenne", "low": "priorité basse",
           "people": "{n} personne(s), {kids} enfant(s), {parts} parts fiscales.",
           "footer": "Note rapide générée à partir d'un modèle, sans IA. Usage interne conseiller ; ne constitue pas un conseil en investissement."},
    "de": {"title": "Notiz zum Erstgespräch (Kurzversion): {names}", "snapshot": "Kunde auf einen Blick",
           "numbers": "Kennzahlen", "topics": "Gesprächsthemen", "checks": "Zu bestätigende Daten",
           "ok": "Alle Prüfungen bestanden.", "item": "Position", "amount": "Betrag",
           "assets": "Gesamtvermögen", "imposable": "Zu versteuerndes Einkommen", "rfr": "Referenzeinkommen (RFR)",
           "tax": "Einkommensteuer (netto)", "per": "Ungenutzter PER-Spielraum", "high": "hoch", "medium": "mittel",
           "low": "niedrig", "people": "{n} Person(en), {kids} Kinder, {parts} Steueranteile.",
           "footer": "Kurznotiz aus einer Vorlage, ohne KI. Nur für den internen Gebrauch des Beraters; keine Anlageberatung."},
}


def quick_brief(client: ClientFile, checks: list[Check], flags: list[Flag], lang: str = "en") -> str:
    from .i18n import money
    q = QUICK[lang]
    p, a, s = client.profile, client.avis, client.statement
    names = " & ".join(x.name for x in p.people)
    out = [f"# {q['title'].format(names=names)}", "", f"## {q['snapshot']}"]
    for x in p.people:
        out.append(f"- {x.name}, {x.age}")
    if a:
        out.append("- " + q["people"].format(n=len(p.people), kids=p.children, parts=f"{a.nombre_parts:g}"))
    out += ["", f"## {q['numbers']}", f"| {q['item']} | {q['amount']} |", "|---|---|"]
    if s:
        out.append(f"| {q['assets']} | {money(s.grand_total, lang)} |")
    if a:
        for key, val in (("imposable", a.revenu_imposable), ("rfr", a.revenu_fiscal_reference),
                         ("tax", a.impot_net),
                         ("per", (a.plafond_per_declarant1 or 0) + (a.plafond_per_declarant2 or 0))):
            if val is not None:
                out.append(f"| {q[key]} | {money(val, lang)} |")
    out += ["", f"## {q['topics']}"]
    for f in flags:
        out.append(f"**{f.title} ({q[f.priority]}).** {f.reason}")
        out.append("")
    failed = [c for c in checks if not c.passed]
    out += [f"## {q['checks']}"]
    out += [f"- {c.name}: {c.detail}" for c in failed] or [q["ok"]]
    out += ["", f"*{q['footer']}*"]
    return "\n".join(out)
