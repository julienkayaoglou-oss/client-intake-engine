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
