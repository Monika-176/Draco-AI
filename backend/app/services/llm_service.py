# llm_service.py
# Calls Gemini to extract/structure the startup idea
import json
import os
import time
from pathlib import Path
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field, ValidationError

from app.schemas.idea_schema import IdeaExtractRequest, IdeaExtractResponse

# Load backend/.env if present, falling back to standard process env
_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_FALLBACK_MODEL = "gemini-3.6-flash"


def get_fallback_model(primary_model: str) -> str:
    candidate = os.getenv("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip() or DEFAULT_FALLBACK_MODEL
    return candidate if candidate != primary_model else ""


class _GeminiIdeaSchema(BaseModel):
    startup_name: str = Field(..., description="Extracted or refined startup name")
    problem: str = Field(..., description="Core real-world problem identified")
    solution: str = Field(..., description="Proposed product or service solution")
    target_audience: str = Field(..., description="Target customer segment")
    industry: str = Field(..., description="Primary industry or sector")
    business_model: str = Field(..., description="Revenue generation mechanism")
    keywords: List[str] = Field(
        ...,
        description="3 to 7 relevant domain and technology keywords",
    )


class LLMServiceError(Exception):
    """Custom exception for LLM extraction failures."""

    def __init__(self, message: str, status_code: int = 502):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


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


class GeminiIdeaExtractor:
    def __init__(self) -> None:
        self._refresh_config()

    def _refresh_config(self) -> None:
        load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        # Configurable via GEMINI_MODEL in environment; defaults to gemini-3.5-flash-lite
        self.model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        self.fallback_model_name = get_fallback_model(self.model_name)

    def _get_client(self) -> genai.Client:
        self._refresh_config()
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            raise LLMServiceError(
                message="GEMINI_API_KEY is missing or not configured on the server.",
                status_code=500,
            )
        return genai.Client(api_key=self.api_key)

    def _build_prompt(self, payload: IdeaExtractRequest) -> str:
        target_aud = payload.target_audience if payload.target_audience else "Not provided by user"
        industry = payload.industry if payload.industry else "Not provided by user"

        return f"""
You are a Senior Startup Idea Analyst for Team Draco, an AI-powered startup validation platform.
Your task is to analyze the user's startup submission and extract structured, factual insights strictly grounded in the provided text.

CRITICAL RULES:
1. Do NOT invent, assume, or fabricate details that are not stated or clearly implied in the input.
2. If specific information (such as business model, target audience, or industry) is missing and cannot be directly inferred from the text, output the exact string: "Not specified".
3. Keep each extracted field concise, clear, and professional (1-3 sentences max per field).
4. Extract 3 to 7 relevant keywords based solely on the submission.

STARTUP SUBMISSION:
- Title: {payload.title}
- Description: {payload.description}
- User-Provided Target Audience: {target_aud}
- User-Provided Industry: {industry}
""".strip()

    def _generate_with_retry(self, client: genai.Client, prompt: str):
        max_retries = 2
        backoff_seconds = [1.5, 3.0]
        last_exc: Exception | None = None
        models = [self.model_name] + ([self.fallback_model_name] if self.fallback_model_name else [])

        for model_idx, model in enumerate(models):
            for attempt in range(max_retries + 1):
                try:
                    return client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=_GeminiIdeaSchema,
                            temperature=0.2,
                        ),
                    )
                except APIError as exc:
                    status = getattr(exc, "code", None) or 502
                    if status in (401, 403):
                        raise LLMServiceError(
                            message="Authentication failed with Gemini API. Verify GEMINI_API_KEY.",
                            status_code=401,
                        ) from exc
                    if status == 400:
                        raise LLMServiceError(
                            message=f"Gemini API rejected the request: {exc.message}",
                            status_code=400,
                        ) from exc
                    if _is_transient_error(exc):
                        last_exc = exc
                        if attempt < max_retries:
                            time.sleep(backoff_seconds[attempt])
                            continue
                        if model_idx + 1 < len(models):
                            break
                    if status == 429:
                        raise LLMServiceError(
                            message="Gemini API rate limit exceeded. Please try again shortly.",
                            status_code=429,
                        ) from exc
                    raise LLMServiceError(
                        message=f"Gemini API error: {exc.message}",
                        status_code=502,
                    ) from exc
                except Exception as exc:
                    if _is_transient_error(exc):
                        last_exc = exc
                        if attempt < max_retries:
                            time.sleep(backoff_seconds[attempt])
                            continue
                        if model_idx + 1 < len(models):
                            break
                    raise LLMServiceError(
                        message=f"Unexpected error communicating with Gemini API: {str(exc)}",
                        status_code=502,
                    ) from exc

        raise LLMServiceError(
            message=f"Gemini API temporary error after retries: {str(last_exc)}",
            status_code=502,
        )

    def extract_idea(self, payload: IdeaExtractRequest) -> IdeaExtractResponse:
        client = self._get_client()
        prompt = self._build_prompt(payload)
        response = self._generate_with_retry(client, prompt)

        if not response.text:
            raise LLMServiceError(
                message="Gemini returned an empty response.",
                status_code=502,
            )

        try:
            raw_data = json.loads(response.text)
            parsed = _GeminiIdeaSchema.model_validate(raw_data)
            return IdeaExtractResponse(
                startup_name=parsed.startup_name,
                problem=parsed.problem,
                solution=parsed.solution,
                target_audience=parsed.target_audience,
                industry=parsed.industry,
                business_model=parsed.business_model,
                keywords=parsed.keywords,
                geographic_scope=payload.geographic_scope or "Global",
            )
        except (json.JSONDecodeError, ValidationError) as exc:
            raise LLMServiceError(
                message=f"Failed to parse structured JSON from LLM response: {str(exc)}",
                status_code=502,
            ) from exc


gemini_extractor = GeminiIdeaExtractor()