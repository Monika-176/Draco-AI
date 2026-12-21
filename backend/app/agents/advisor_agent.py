import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field

# Load backend/.env if present, falling back to standard process env
_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_FALLBACK_MODEL = "gemini-3.6-flash"


class _AdvisorStructuredOutput(BaseModel):
    reply: str = Field(
        ...,
        description="Clear, practical, and well-structured advisor response grounded in the startup analysis context.",
    )
    suggested_followups: List[str] = Field(
        default_factory=list,
        description="2 to 4 concise follow-up questions relevant to this startup.",
    )


def _is_transient_error(exc: Exception) -> bool:
    status = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    if status in (429, 500, 502, 503, 504):
        return True
    msg = str(exc).lower()
    return any(
        token in msg
        for token in (
            "high demand",
            "unavailable",
            "overloaded",
            "resource_exhausted",
            "rate limit",
            "temporarily",
            "deadline exceeded",
        )
    )


def _get_genai_client() -> genai.Client:
    load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError("GEMINI_API_KEY is missing or not configured on the server.")
    return genai.Client(api_key=api_key)


def _get_model_name() -> str:
    load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def _compact_context(context: Dict[str, Any]) -> str:
    """Serialize analysis context cleanly while trimming oversized raw research dumps."""
    safe_payload: Dict[str, Any] = {}
    for key in (
        "startup_name",
        "problem",
        "solution",
        "target_audience",
        "industry",
        "business_model",
        "keywords",
        "geographic_scope",
        "idea",
        "market_opportunity",
        "competitor_analysis",
        "mvp_recommendations",
        "gtm_strategy",
        "swot_risk_analysis",
    ):
        val = context.get(key)
        if val is not None:
            safe_payload[key] = val

    serialized = json.dumps(safe_payload, default=str)
    if len(serialized) > 24000:
        serialized = serialized[:24000] + "... [context truncated]"
    return serialized


def _generate_with_retry(
    client: genai.Client,
    model_name: str,
    prompt: str,
    system_instruction: str,
):
    max_retries = 2
    backoff_seconds = [1.5, 3.0]
    last_exc: Optional[Exception] = None
    fallback = os.getenv("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip() or DEFAULT_FALLBACK_MODEL
    models = [model_name] + ([fallback] if fallback and fallback != model_name else [])

    for model_idx, model in enumerate(models):
        for attempt in range(max_retries + 1):
            try:
                return client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=_AdvisorStructuredOutput,
                        temperature=0.35,
                    ),
                )
            except Exception as exc:
                if _is_transient_error(exc):
                    last_exc = exc
                    if attempt < max_retries:
                        time.sleep(backoff_seconds[attempt])
                        continue
                    if model_idx + 1 < len(models):
                        break
                raise exc

    raise RuntimeError(f"Advisor call failed after retries: {last_exc}")


def run_conversational_advisor(
    message: str,
    context: Optional[Dict[str, Any]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """
    Answer follow-up founder questions using the extracted idea and upstream
    market, competitor, MVP, GTM, and SWOT/risk analysis outputs.
    """
    cleaned_message = (message or "").strip()
    if not cleaned_message:
        return {
            "status": "error",
            "reply": "Please enter a question so the advisor can help.",
            "suggested_followups": [],
            "errors": [{"stage": "advisor", "message": "Empty message provided."}],
        }

    try:
        client = _get_genai_client()
        model_name = _get_model_name()
    except Exception as exc:
        return {
            "status": "error",
            "reply": str(exc),
            "suggested_followups": [],
            "errors": [{"stage": "advisor", "message": str(exc)}],
        }

    context_block = _compact_context(context or {})

    turns_text: List[str] = []
    for item in (history or [])[-8:]:
        role = (item.get("role") or "user").strip().lower()
        content = (item.get("content") or "").strip()
        if content:
            speaker = "Founder" if role in ("user", "founder") else "Advisor"
            turns_text.append(f"{speaker}: {content}")

    conversation_history_str = "\n".join(turns_text) if turns_text else "No prior turns."

    system_instruction = """
You are the Conversational Startup Advisor Agent for Team Draco's Startup Validation Platform.
Your job is to help founders reason through trade-offs, next steps, prioritization, pricing,
go-to-market execution, MVP scoping, and risk mitigation based on their startup's analysis.

Rules:
1. Ground your advice in the provided startup context (idea, market opportunity, competitors,
   MVP recommendations, GTM strategy, and SWOT/risk analysis).
2. If something is not present in the context, state that clearly rather than fabricating facts.
3. Keep responses practical, structured, and concise so they are easy to read during a live demo.
4. Provide 2-4 relevant follow-up prompts the founder might ask next.
""".strip()

    prompt = f"""
STARTUP VALIDATION CONTEXT (JSON):
{context_block}

RECENT CONVERSATION:
{conversation_history_str}

CURRENT FOUNDER QUESTION:
{cleaned_message}
""".strip()

    try:
        response = _generate_with_retry(
            client=client,
            model_name=model_name,
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if not response.text:
            return {
                "status": "error",
                "reply": "The advisor returned an empty response. Please try again.",
                "suggested_followups": [],
                "errors": [{"stage": "advisor", "message": "Empty LLM response."}],
            }

        parsed = _AdvisorStructuredOutput.model_validate_json(response.text)
        return {
            "status": "ok",
            "reply": parsed.reply,
            "suggested_followups": parsed.suggested_followups[:4],
            "errors": [],
        }

    except APIError as exc:
        err_msg = f"Gemini API error: {getattr(exc, 'message', str(exc))}"
        return {
            "status": "error",
            "reply": err_msg,
            "suggested_followups": [],
            "errors": [{"stage": "advisor", "message": err_msg}],
        }
    except Exception as exc:
        err_msg = f"Advisor generation failed: {str(exc)}"
        return {
            "status": "error",
            "reply": err_msg,
            "suggested_followups": [],
            "errors": [{"stage": "advisor", "message": err_msg}],
        }