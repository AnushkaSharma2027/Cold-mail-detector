"""
gemini_helper.py
Handles all Gemini API calls + prompt engineering for the Cold Mail Detector.
"""

import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")  # change here if your key doesn't have access yet

if API_KEY:
    genai.configure(api_key=API_KEY)

_model = None


def get_model():
    global _model
    if _model is None:
        _model = genai.GenerativeModel(MODEL_NAME)
    return _model


PROMPT_TEMPLATE = """You are an expert email classifier. Analyze the email below and decide
whether it is a COLD EMAIL (unsolicited outreach — sales pitch, recruiting spam,
link-building request, "quick call?" networking ask, generic templated message)
or a GENUINE EMAIL (personal, expected, transactional, or a real conversation).

Respond ONLY with valid JSON, no markdown fences, no extra text, in this exact shape:
{{
  "label": "Cold Email" or "Genuine Email",
  "confidence": <integer 0-100>,
  "reasons": ["short reason 1", "short reason 2", "short reason 3"]
}}

Base "reasons" on concrete signals you find, e.g. generic greeting ("Dear Sir/Madam",
"Hi there"), no personalization, sales/pitch language, unsolicited link or CTA,
mass-email tone, urgency pressure, mismatched sender context, etc. Keep each reason
under 12 words.

Email to analyze:
---
{email_text}
---
"""


def _extract_json(raw_text: str) -> dict:
    """Gemini sometimes wraps JSON in ```json fences — strip them before parsing."""
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip("` \n")
    return json.loads(cleaned)


def analyze_email(email_text: str) -> dict:
    """
    Sends one email to Gemini and returns a dict:
    {label, confidence, reasons} or {error: "..."} on failure.
    """
    if not API_KEY:
        return {"error": "GEMINI_API_KEY missing. Check your .env file."}

    if not email_text or not email_text.strip():
        return {"error": "Empty email text."}

    try:
        model = get_model()
        response = model.generate_content(
            PROMPT_TEMPLATE.format(email_text=email_text.strip())
        )
        result = _extract_json(response.text)

        # basic validation / defaults
        result.setdefault("label", "Unknown")
        result.setdefault("confidence", 0)
        result.setdefault("reasons", [])
        return result

    except json.JSONDecodeError:
        return {"error": "Could not parse model response. Try again."}
    except Exception as e:
        return {"error": f"Gemini API error: {e}"}


def analyze_batch(email_texts: list[str]) -> list[dict]:
    """Runs analyze_email over a list of emails, returns list of result dicts."""
    results = []
    for text in email_texts:
        results.append(analyze_email(text))
    return results
