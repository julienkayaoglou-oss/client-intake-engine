# Client Intake Engine (France / Luxembourg)

A wealth manager gets a new client. The client sends their **French tax notice** (avis d'impôt)
and their **bank statement**. This tool reads both, checks the numbers, finds the topics to
discuss, and writes a **one-page first meeting brief** for the advisor.

**Live demo:** https://client-intake-engine.streamlit.app/
3 fictional clients, a search bar, an **Add a client** page, donut charts with € and %, advisor flags with
sources, a one-page brief you can download as PDF, and the whole app in **English, French and German**.
The AI is switched off on the public demo, so it costs nothing.

### What you can do
- **Portfolio tab:** every investment with its industry, its market (France, Europe, USA, world) and its stock
  exchange (Euronext Paris, Nasdaq...), found from the ISIN code in `engine/portfolio.py`.
- **Simulations tab:** pay money into a PER and see the tax saved; flat tax or tax scale for investment income;
  invest cash or sell part of the biggest share and see which flags disappear (`engine/simulate.py`).
- **News tab:** only the news that concern the client (tax changes where they live or work, companies and sectors
  they own, rates that move their savings), each with the reason in the client's own numbers. Trusted sources
  only, listed in `engine/news.py` and checked by a test. The app never says buy or sell (MiFID II): it shows
  what to discuss.
- **Balance sheet tab:** bank accounts + real estate - loans = net wealth; real estate wealth tax (IFI) estimate;
  monthly budget, what can be saved, debt ratio (35% bank limit) and safety cushion.
- **Income tax tab (`engine/incometax.py`):** the household's French income tax calculated the way a tax course
  teaches it, in 7 steps: parts, income by category, total income to taxable income, the scale with the course
  formula (R × t) − (K × N), cap on the family quotient and décote, foreign salary credit, reductions and credits
  (10,000 € cap), flat tax and social charges. Simulations: micro-foncier or real regime (with rental loss),
  10% or real work costs (official km scale), attach an adult child or give a deductible allowance, credits for help
  at home and childcare, withholding tax rate (household, individual, neutral). All numbers from the official 2026
  aide-mémoire (2025 income).
- **Track record (Portfolio tab, `engine/track.py`):** type a share, the day it was bought and how many shares.
  The app finds the price of that day, applies every split since (15 Nvidia shares of 2011 = 600 today), adds the
  dividends, and shows the value today, the gain, the return per year, the same money in an index (CAC 40, S&P 500,
  MSCI World), and the tax if sold (flat tax or PEA). Month-by-month chart and a slide in the presentation.
- **Know the client tab:**
  - *Personal map (interactive):* the family, what each person owns alone or together, companies, the loans, and who
    receives each assurance-vie. Hover to light up the links, click for the details, buttons to hide a group. Plain SVG
    and JavaScript, no outside library (`engine/worldmap.py`).
  - *KYC file:* identity, tax residence (CRS, FATCA), origin of the wealth and of the funds, politically exposed person,
    sanctions check, job status (permanent or fixed-term contract, temp work, self-employed, company owner...), family and heirs, with a "file complete" score and the list of what is missing (CMF L561-5 to L561-10).
  - *Investor profile (MiFID II):* about 50 answers in 7 blocks that follow the ESMA 2022 guidelines (who the client is,
    financial situation and capacity for loss, knowledge and experience per product family, an 18-question test with
    questions per product family (a wrong answer removes that family), goals with horizons, risk, sustainability
    preferences). Contradictions are listed. The most prudent answer wins. Risk of each line on the 1-7 scale, does the
    portfolio fit, and a draft suitability report (PDF).
- **Inheritance tab:** if one person died today, who receives what and the tax: spouse options (with or without a
  donation au dernier vivant), blended family, universal community, no children (parents, brothers and sisters),
  gifts of the last 15 years, 20% off the main home, assurance-vie by beneficiary (before and after age 70), Dutreil
  commitment on a company; partner without protection is flagged. Cash available to pay the tax. Both deaths compared
  for each spouse option.
- **Ideas to study for this client (`engine/strategy.py`):** chosen from the client's own facts: family SCI, holding,
  Dutreil pact, gift of bare ownership, donation-partage, gifts now, dernier vivant, will, assurance-vie clause,
  money to pay the tax. Each idea says why for this client, what to watch, and its sources. Always "to study with the
  notary or a tax lawyer", never a decision.
- **Fees, retirement, follow-up:** yearly fees and their cost over 10 years; retirement projection to age 95;
  reminders found in the documents (PEA 5 years, assurance-vie 8 years, age 70, 31 December) plus tasks, as a calendar file.
- **Compare clients:** all clients side by side, sortable, with what each one owns.
- **Update documents:** a new tax notice or bank statement can replace the old one on an existing client.
- **Guided tour:** 22 steps, one for every tab and every sub-tab, each with one sentence (button on the home page and in the sidebar).
- **Consistent sample numbers:** the totals on each sample tax notice are computed by the app's own tax engine
  (`sample_data/make_samples.py`), so the notice, the "Income tax" tab and the brief show the same figures.

### How to add a client
- **Type the numbers (free):** copy the boxes of the tax notice and the bank accounts into a form. No AI.
- **Upload documents (AI):** the AI reads the avis d'impôt and the statement. Locked on the public demo.
- **Open a saved client file:** every client can be downloaded as a small `.json` file and opened again later.

Clients you add stay only in your browser tab (nothing is stored on a server). Use fictional data only.

All data in this project is **fictional**.

---

## How it works (5 steps)

| Step | What happens | Who does it | File |
|---|---|---|---|
| 1. Read | Take the text out of the PDF | Python (pdfplumber) | `engine/pdf_reader.py` |
| 2. Extract | Find the numbers and fill a fixed form | **AI** (Claude) | `engine/extractor.py`, `engine/schema.py` |
| 3. Check | Redo the document's math to catch AI mistakes | Python | `engine/validator.py` |
| 4. Flag | Fixed rules find the topics for the advisor | Python, **no AI** | `engine/rules.py` |
| 5. Write | Turn facts and flags into a one-page brief (download as PDF) | **AI** (Claude) | `engine/brief.py`, `engine/report.py` |

The client form (age, nationality, country of work, children) is filled by the advisor in the
dashboard, because these facts are not on the documents.

**Why is step 4 not AI?** A bank must explain every decision. A fixed rule gives the same
answer every time, can be tested, and shows its source. The AI is used only where it is
strong: reading messy documents (step 2) and writing clear text (step 5).

---

## The 8 advisor flags

| # | Flag | Fires when | Kind |
|---|---|---|---|
| 1 | Retirement plan (PER) | Marginal tax rate ≥ 30% and unused PER room on the tax notice | law + policy |
| 2 | Investment income at 31.4% | More than €2,000 of dividends, interest and gains taxed at the flat tax | law + policy |
| 3 | High income surcharge | Revenu fiscal de référence > €250,000 (single) / €500,000 (couple) | law |
| 4 | Too much in one company | One stock > 10% of all assets | policy |
| 5 | Too much cash | Cash > 10% of all assets | policy |
| 6 | Assurance-vie and age 70 | Client is 60-69 (window closing) or 70+ | law + policy |
| 7 | Open a PEA early | French resident with shares in a normal account and no PEA | law |
| 8 | International client | Client is a citizen of, lives in, or works in another country | country table |

**Every number has a source** in `engine/sources.py`: its value, "law" or "policy", a link,
and the date it was checked. The dashboard shows them in the **Sources** tab.
"Policy" numbers are our own choices: you must be able to explain why you chose them.

**Countries** are in `engine/countries.py`. Luxembourg and the USA are filled in.
Switzerland, Belgium, Germany, Italy, Spain, the Netherlands, Liechtenstein and Canada are
listed as "to research": the engine tells the advisor to check them manually instead of
inventing anything.

---

## Setup on your computer (one time)

1. **Install Python** 3.11 or newer from python.org (on Windows, tick "Add Python to PATH").
2. Open a terminal in this folder and run:
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)
   source .venv/bin/activate     (Mac)
   pip install -r requirements.txt
   ```
3. **Try it without any AI** (uses the sample client):
   ```
   streamlit run app.py
   ```
   Your browser opens the dashboard.
4. **Connect the AI** (only needed to read your own PDFs and write the brief with AI):
   create an API key at console.anthropic.com, copy `.env.example` to a new file called `.env` and
   paste the key after `ANTHROPIC_API_KEY=`. The `.env` file stays on your computer and is never uploaded
   (it is in `.gitignore`). **Never paste your key in a chat or in the code.**
5. **AI on the online demo (optional, costs money per use):** in Streamlit Cloud, open the app's
   Settings > Secrets and add `ANTHROPIC_API_KEY = "..."` **and** `APP_PASSWORD = "..."`. The AI then
   works only after the owner types the password in the sidebar, so visitors cannot spend your money.
   Set a monthly spending limit in the Anthropic Console first.

## Where the code is
| Folder | What it holds |
|---|---|
| `engine/` | every rule and calculation, with no screen code (easy to test) |
| `app.py` | the sidebar and the page of one client, with its tabs |
| `ui/pages.py` | pages without a client: home, add a client, compare, how it works |
| `ui/nav.py` | navigation, client list, client numbers, guided tour |
| `ui/forms.py`, `ui/widgets.py` | forms and small display pieces (number cards, donut charts, news cards) |
| `ui/data.py`, `ui/style.py` | live market data with its cache, and the look (CSS, colours) |

## Run the tests
```
pytest
```
Each test checks one rule. If someone breaks a rule by mistake, a test turns red.

## The 3 sample clients (all fictional)

| Client | Story | Flags that fire |
|---|---|---|
| Hélène & Thomas Mercier | Couple near Luxembourg, Thomas works in Luxembourg, Hélène is French-American | PER, concentration, international (LU, US), investment tax, cash, open a PEA |
| Bernard & Monique Durand | Retired couple (72, 70), €1.5M, sold shares in 2025, Monique is also Belgian | High income surcharge, concentration (LVMH 20%), international (BE), investment tax, assurance-vie after 70 |
| Léa Martin | 29, single, lives near Geneva, works in Switzerland, mostly cash | PER, international (CH), cash, open a PEA |

Each client folder in `sample_data/clients/` has the tax notice PDF, the statement PDF, the correct
extraction (`client.json`) and an example brief (`brief.md`). Make the documents again with:
```
python sample_data/make_samples.py
```

---

## Add your own rule (optional)

Open `engine/rules.py` and find `rule_my_rule`. Steps:
1. Add your threshold to `engine/sources.py`, with its source and "law" or "policy".
2. Write the check: look at `c.avis`, `c.statement` or `c.profile`.
3. Return a `Flag(...)` if it fires, or `None`.
4. Add a test in `tests/test_engine.py`.

---

## Known limits (good to say in an interview)

- Scanned PDFs (photos of paper) are not supported yet: they need OCR.
- The marginal tax rate ignores the family quotient cap (simplification).
- The sample tax notice is a simplified fictional layout, not the real DGFiP form.
- Not investment advice. A tool to prepare a meeting, the advisor decides.

## Next phases

- **Phase 2:** fill in more countries (Switzerland, Belgium, Germany...).
- **Phase 3:** done: gifts to children, risk profile (MiFID), real estate wealth tax (IFI), inheritance.
  Still to do: Luxembourg tax return.
