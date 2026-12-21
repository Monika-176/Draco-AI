"""DEPRECATED / UNUSED: Superseded by app.services.market_analysis_service (called via market_research_agent).

Kept temporarily for reference; this module uses a legacy schema (`customer_segmentation`)
and is not wired into the FastAPI routes.
"""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.schemas.idea_schema import IdeaExtractResponse

_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"


def _refresh_env() -> None:
    load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)


def _is_transient_error(exc: Exception) -> bool:
    status = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    if status in (429, 500, 502, 503, 504):
        return True
    msg = str(exc).lower()
    return any(
        token in msg
        for token in (
            "503",
            "unavailable",
            "high demand",
            "overloaded",
            "resource_exhausted",
            "rate limit",
            "temporarily",
            "deadline exceeded",
            "timed out",
            "timeout",
        )
    )


class MarketOpportunityOutput(BaseModel):
    market_opportunity: Dict[str, Any] = Field(
        ...,
        description="Market size context, growth drivers, and industry trends",
    )
    customer_segmentation: List[Dict[str, Any]] = Field(
        ...,
        description="Target customer segments, personas, pain points, and willingness to pay",
    )
    sources: List[Dict[str, str]] = Field(
        ...,
        description="Reference sources or evidence titles/URLs",
    )
    limitations: List[str] = Field(
        ...,
        description="Data caveats, assumptions, and verification limitations",
    )


def _call_market_model(client: genai.Client, model_name: str, prompt: str) -> str:
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MarketOpportunityOutput,
            temperature=0.25,
        ),
    )
    return response.text or ""


def _generate_with_retry(client: genai.Client, model_name: str, fallback_model_name: str, prompt: str) -> str:
    max_retries = 4
    backoff_seconds = [2.0, 4.0, 8.0, 12.0]
    last_exc: Optional[Exception] = None

    for attempt in range(max_retries + 1):
        try:
            return _call_market_model(client, model_name, prompt)
        except Exception as exc:
            last_exc = exc
            if _is_transient_error(exc) and attempt < max_retries:
                time.sleep(backoff_seconds[attempt])
                continue
            break

    if (
        last_exc is not None
        and _is_transient_error(last_exc)
        and fallback_model_name
        and fallback_model_name != model_name
    ):
        return _call_market_model(client, fallback_model_name, prompt)

    if isinstance(last_exc, BaseException):
        raise last_exc

    raise RuntimeError("Market opportunity generation failed after retries.")


def run_market_opportunity_analysis(
    idea: IdeaExtractResponse,
    geographic_scope: Optional[str] = None,
    research_context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    _refresh_env()
    scope = (geographic_scope or idea.geographic_scope or "Global").strip() or "Global"
    errors: List[Dict[str, str]] = []

    extracted_sources: List[Dict[str, str]] = []
    if isinstance(research_context, dict):
        for src in research_context.get("sources") or []:
            if isinstance(src, dict) and src.get("url"):
                extracted_sources.append({
                    "title": str(src.get("title") or "Research Source"),
                    "url": str(src.get("url")),
                })

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    fallback_model_name = os.getenv("GEMINI_FALLBACK_MODEL", "").strip()

    if api_key and api_key != "your_gemini_api_key_here":
        try:
            client = genai.Client(api_key=api_key)
            prompt = f"""
You are a Market Opportunity & Customer Segmentation Analyst for Team Draco.
Analyze the startup idea below and produce grounded, non-hallucinated market opportunity and segmentation insights.
Do NOT invent exact TAM/SAM/SOM dollar figures unless supported by provided research context; explain qualitative market drivers, growth dynamics, and buyer segments clearly.

STARTUP IDEA:
- Name: {idea.startup_name}
- Problem: {idea.problem}
- Solution: {idea.solution}
- Target Audience: {idea.target_audience}
- Industry: {idea.industry}
- Business Model: {idea.business_model}
- Geographic Scope: {scope}
- Keywords: {", ".join(idea.keywords) if idea.keywords else "None"}

PRIOR RESEARCH CONTEXT (if any):
{json.dumps(research_context or {}, default=str)[:3000]}
""".strip()

            raw_text = _generate_with_retry(client, model_name, fallback_model_name, prompt)

            if raw_text:
                parsed = MarketOpportunityOutput.model_validate(json.loads(raw_text))
                merged_sources = parsed.sources or extracted_sources
                limitations = parsed.limitations or [
                    "Estimates are directional and require primary customer interviews and verified industry reports.",
                    f"Scoped to {scope}; local regulatory and pricing dynamics may vary.",
                ]
                return {
                    "analyzed_at": datetime.now(timezone.utc).isoformat(),
                    "geographic_scope": scope,
                    "market_opportunity": parsed.market_opportunity,
                    "customer_segmentation": parsed.customer_segmentation,
                    "sources": merged_sources,
                    "limitations": limitations,
                    "errors": errors,
                }
        except Exception as exc:
            errors.append({
                "stage": "market_opportunity_agent",
                "message": str(exc),
            })
    else:
        errors.append({
            "stage": "market_opportunity_agent",
            "message": "GEMINI_API_KEY not configured; using structured baseline fallback.",
        })

    return {
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "geographic_scope": scope,
        "market_opportunity": {
            "overview": f"Opportunity in {idea.industry} ({scope}) addressing: {idea.problem}",
            "value_proposition": idea.solution,
            "business_model": idea.business_model,
            "key_trends": idea.keywords,
        },
        "customer_segmentation": [
            {
                "segment": idea.target_audience,
                "core_pain_point": idea.problem,
                "proposed_solution": idea.solution,
                "priority": "Primary",
            }
        ],
        "sources": extracted_sources,
        "limitations": [
            "Baseline structured output generated without verified third-party market sizing reports.",
            f"Scoped to {scope}; validate segment willingness to pay before scaling.",
        ],
        "errors": errors,
    }