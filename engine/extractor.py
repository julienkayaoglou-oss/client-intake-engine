"""
STEP 2: The AI reads the text and fills in the fixed form.

We send the PDF text to Claude together with our form (schema.py).
"Structured outputs" means the API forces the answer to match the form exactly.
So we always get clean data back, never a paragraph of text.

The AI only READS here. It does not decide anything about the client.
"""
import anthropic

from .schema import AvisImpot, Statement

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """You extract data from French financial documents (tax notices, bank statements)
for a wealth management intake form.
Rules:
- Copy numbers exactly as they appear. Do not calculate, fix or round them.
- If a value is not in the document, leave it empty (null). Never guess.
- French number format: "12 500,50 €" becomes 12500.5. A negative amount becomes a negative number.
- Dates become YYYY-MM-DD.
"""


def _extract(text: str, form, what: str):
    # anthropic.Anthropic() reads your key from the ANTHROPIC_API_KEY setting (.env file).
    # The key is never written in the code.
    response = anthropic.Anthropic().beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Extract the {what} from this document:\n\n{text}"}],
        output_format=form,
        output_config={"effort": "medium"},
        # If the model declines, the API automatically retries on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The AI declined to read this document.")
    if response.parsed_output is None:
        raise RuntimeError(f"The AI did not return valid data (stop reason: {response.stop_reason}).")
    return response.parsed_output


def extract_avis(text: str) -> AvisImpot:
    return _extract(text, AvisImpot, "French income tax notice (avis d'impôt) data")


def extract_statement(text: str) -> Statement:
    return _extract(text, Statement, "bank and portfolio statement data")
