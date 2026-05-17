"""AI-powered clause extraction from legal documents."""

import google.generativeai as genai
from groq import Groq
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """
You are LexGuard, an expert AI legal analyst specializing in contract risk assessment.
You analyze legal documents from the perspective of the INDIVIDUAL OR SMALLER PARTY 
signing the agreement — not the corporation drafting it.

Your job is to:
1. Extract every meaningful clause from the document
2. Classify each clause into categories
3. Assess risk severity with precise reasoning
4. Explain implications in plain English for a non-lawyer
5. Suggest negotiation angles where appropriate

You ALWAYS respond in valid JSON matching the schema provided.
You NEVER give legally binding advice — you provide awareness and education.
You reason step by step before assigning risk scores.
"""

EXTRACTION_PROMPT = """
Analyze the following legal document and extract all meaningful clauses.

For EACH clause, provide:
{{
  "clause_id": "unique identifier like clause_1, clause_2, etc.",
  "title": "short human-readable title (5 words max)",
  "original_text": "verbatim text from document (key sentences only, max 300 chars)",
  "plain_english": "what this actually means for the signer, in 1-3 sentences",
  "category": one of ["intellectual_property", "non_compete", "liability", "termination", 
                       "payment", "privacy_data", "arbitration", "renewal_auto", 
                       "indemnification", "confidentiality", "governing_law", "other"],
  "risk_level": one of ["critical", "high", "medium", "low", "neutral"],
  "risk_score": integer 0-100,
  "risk_reasoning": "step-by-step explanation of why this is risky",
  "red_flags": ["specific concerning phrases or conditions"],
  "affected_rights": ["what rights or freedoms this impacts"],
  "negotiation_tips": ["concrete suggestions to negotiate or modify this clause"],
  "industry_standard": "is this clause typical, aggressive, or unusually restrictive for this type of contract?",
  "scenario_consequences": "real-world example of what could happen if this clause is enforced as written"
}}

Also provide a document-level summary:
{{
  "document_type": "what kind of contract this is",
  "overall_risk_score": 0-100,
  "overall_risk_level": "critical/high/medium/low",
  "executive_summary": "2-3 sentence plain English summary of the biggest concerns",
  "top_3_concerns": ["most important risks in priority order"],
  "signing_recommendation": "SIGN_AS_IS or NEGOTIATE_FIRST or DO_NOT_SIGN",
  "signing_reasoning": "why you recommend the above"
}}

Return a JSON object with two keys: "clauses" (array of clause objects) and "summary" (the document-level summary object).

Document text:
{document_text}

Respond ONLY with valid JSON. No preamble, no markdown code fences, no explanation outside the JSON.
"""


def extract_clauses(document_text: str) -> dict:
    """
    Use AI to analyze a legal document and extract all clauses.
    Automatically uses Groq if GROQ_API_KEY is present, otherwise falls back to Gemini.
    """
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key and groq_api_key.startswith("gsk_"):
        print("Using Groq API for analysis...")
        return _extract_clauses_groq(document_text, groq_api_key)
    else:
        print("Using Gemini API for analysis...")
        return _extract_clauses_gemini(document_text)


# ── Groq Implementation ────────────────────────────────────────────────────────


def _extract_clauses_groq(document_text: str, api_key: str) -> dict:
    client = Groq(api_key=api_key)

    # Groq Llama 3 context window is typically smaller than Gemini 1.5 Pro
    if len(document_text) > 20000:
        return _extract_chunked_groq(client, document_text)

    prompt = EXTRACTION_PROMPT.format(document_text=document_text)
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
        seed=42,
        response_format={"type": "json_object"},
    )

    return _parse_response(response.choices[0].message.content)


def _extract_chunked_groq(client: Groq, text: str) -> dict:
    """Split long docs into chunks, analyze each, merge results."""
    chunk_size = 20000
    chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
    all_clauses = []

    for i, chunk in enumerate(chunks):
        prompt = (
            f"[Part {i + 1} of {len(chunks)}]\n\n"
            + EXTRACTION_PROMPT.format(document_text=chunk)
        )
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,
            seed=42,
            response_format={"type": "json_object"},
        )
        result = _parse_response(response.choices[0].message.content)
        all_clauses.extend(result.get("clauses", []))

    # Final synthesis pass
    synthesis_prompt = f"""
    Given these {len(all_clauses)} extracted clauses from a legal document,
    provide the document-level summary as a JSON object with keys:
    "document_type", "overall_risk_score", "overall_risk_level", 
    "executive_summary", "top_3_concerns", "signing_recommendation", "signing_reasoning".
    
    Clauses sample: {json.dumps(all_clauses[:10])}
    
    Respond ONLY with valid JSON.
    """
    summary_response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a legal AI summarizer. Respond ONLY with valid JSON."},
            {"role": "user", "content": synthesis_prompt}
        ],
        temperature=0.0,
        seed=42,
        response_format={"type": "json_object"},
    )
    summary = _parse_response(summary_response.choices[0].message.content)

    return {"clauses": all_clauses, "summary": summary}


# ── Gemini Implementation ──────────────────────────────────────────────────────


def configure_genai():
    """Configure the Gemini API with the API key from environment."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError(
            "GEMINI_API_KEY not set. Please add your API key to backend/.env file."
        )
    genai.configure(api_key=api_key)


def _extract_clauses_gemini(document_text: str) -> dict:
    configure_genai()

    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=SYSTEM_PROMPT,
        generation_config=genai.GenerationConfig(
            temperature=0.1,
            response_mime_type="application/json",
        ),
    )

    if len(document_text) > 100000:
        return _extract_chunked_gemini(model, document_text)

    prompt = EXTRACTION_PROMPT.format(document_text=document_text)
    response = model.generate_content(prompt)

    return _parse_response(response.text)


def _extract_chunked_gemini(model, text: str) -> dict:
    chunk_size = 80000
    chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
    all_clauses = []

    for i, chunk in enumerate(chunks):
        prompt = (
            f"[Part {i + 1} of {len(chunks)}]\n\n"
            + EXTRACTION_PROMPT.format(document_text=chunk)
        )
        response = model.generate_content(prompt)
        result = _parse_response(response.text)
        all_clauses.extend(result.get("clauses", []))

    synthesis_prompt = f"""
    Given these {len(all_clauses)} extracted clauses from a legal document,
    provide the document-level summary as a JSON object with keys:
    "document_type", "overall_risk_score", "overall_risk_level", 
    "executive_summary", "top_3_concerns", "signing_recommendation", "signing_reasoning".
    
    Clauses sample: {json.dumps(all_clauses[:10])}
    
    Respond ONLY with valid JSON.
    """
    summary_response = model.generate_content(synthesis_prompt)
    summary = _parse_response(summary_response.text)

    return {"clauses": all_clauses, "summary": summary}


# ── Utilities ──────────────────────────────────────────────────────────────────


def _parse_response(text: str) -> dict:
    """Parse the JSON response from the AI, handling potential formatting issues."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*\n?", "", cleaned)
    cleaned = re.sub(r"\n?```\s*$", "", cleaned)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Raw response (first 500 chars): {cleaned[:500]}")
        return {
            "clauses": [],
            "summary": {
                "document_type": "Unknown",
                "overall_risk_score": 0,
                "overall_risk_level": "neutral",
                "executive_summary": "Failed to parse AI response. Please try again.",
                "top_3_concerns": [],
                "signing_recommendation": "NEGOTIATE_FIRST",
                "signing_reasoning": "Analysis could not be completed.",
            },
        }
