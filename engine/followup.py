"""
FOLLOW-UP: dates that matter for this client, found automatically, plus the advisor's own tasks.

Automatic reminders (from the documents and sources.py):
  - PEA: 5 years after opening (income tax advantage starts)
  - Assurance-vie: 8 years after opening (yearly allowance on gains)
  - Age 70: payments into assurance-vie after this age are taxed less well at death
  - 31 December: last day to pay into a PER for this year's tax, and end of the temporary home gift
  - Yearly review: one year after today
The list can be downloaded as a calendar file (.ics) for Outlook, Google Calendar or Apple Calendar.
"""
from datetime import date

from .schema import ClientFile
from .sources import N


def _add_years(d: date, n: int) -> date:
    try:
        return d.replace(year=d.year + n)
    except ValueError:          # 29 February
        return d.replace(year=d.year + n, day=28)


def reminders(c: ClientFile, today: date | None = None, lang: str = "fr") -> list[dict]:
    from .ui_text import UI
    today = today or date.today()
    out = []
    for a in c.statement.accounts if c.statement else []:
        if not a.opening_date:
            continue
        opened = date.fromisoformat(a.opening_date)
        if a.account_type == "pea":
            d = _add_years(opened, N("pea_years_for_tax_benefit"))
            if d >= today:
                out.append({"date": d, "text": UI["fu_pea"][lang].format(a=a.account_name), "kind": "auto"})
        if a.account_type == "assurance_vie":
            d = _add_years(opened, 8)
            if d >= today:
                out.append({"date": d, "text": UI["fu_av8"][lang].format(a=a.account_name), "kind": "auto"})
    for p in c.profile.people:
        if 55 <= p.age < 70:          # only when the date is close enough to plan
            d = _add_years(today, 70 - p.age)
            out.append({"date": d, "text": UI["fu_70"][lang].format(n=p.name), "kind": "auto"})
    if any(p.age < N("per_max_deductible_age") for p in c.profile.people):
        out.append({"date": date(today.year, 12, 31), "text": UI["fu_per"][lang], "kind": "auto"})
    home_end = date.fromisoformat(N("donation_home_end"))
    if c.profile.children and home_end >= today:
        out.append({"date": home_end, "text": UI["fu_home"][lang], "kind": "auto"})
    out.append({"date": _add_years(today, 1), "text": UI["fu_review"][lang], "kind": "auto"})
    for t in c.profile.actions:
        out.append({"date": date.fromisoformat(t.due), "text": t.text, "kind": "done" if t.done else "task"})
    return sorted(out, key=lambda r: r["date"])


def to_ics(items: list[dict], client_name: str) -> bytes:
    """A calendar file with one all-day event per reminder."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Client Intake Engine//FR"]
    stamp = date.today().strftime("%Y%m%d") + "T000000Z"
    for i, it in enumerate(items):
        d = it["date"].strftime("%Y%m%d")
        text = f"{client_name}: {it['text']}".replace(",", "\\,").replace(";", "\\;")
        lines += ["BEGIN:VEVENT", f"UID:{d}-{i}-{abs(hash(text)) % 10**8}@client-intake", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{d}", f"SUMMARY:{text}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines).encode()
