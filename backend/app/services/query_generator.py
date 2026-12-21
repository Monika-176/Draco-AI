
# query_generator.py
# Uses Gemini to generate targeted research search queries dynamically.

import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, ValidationError

from app.schemas.idea_schema import IdeaExtractResponse
from app.services.research_prompt import RESEARCH_QUERY_PROMPT

_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_FALLBACK_MODEL = "gemini-3.6-flash"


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
        )
    )


# Structured output expected from Gemini.
class SearchQueries(BaseModel):
    competitors: str
    similar_products: str
    market_size: str
    market_growth: str
    market_trends: str
    customer_demand: str
    customer_segments: str
    market_gaps: str


class GeminiQueryGenerator:

    def __init__(self):
        self._refresh_config()

    def _refresh_config(self):
        load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        self.fallback_model_name = os.getenv("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip() or DEFAULT_FALLBACK_MODEL

    def _get_client(self):
        self._refresh_config()
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY is missing or not configured.")

        return genai.Client(api_key=self.api_key)

    def _build_prompt(self, idea: IdeaExtractResponse):

        return f"""
{RESEARCH_QUERY_PROMPT}

STARTUP INFORMATION:

Startup name:
{idea.startup_name}

Problem:
{idea.problem}

Solution:
{idea.solution}

Target audience:
{idea.target_audience}

Industry:
{idea.industry}

Business model:
{idea.business_model}

Geographic scope:
{idea.geographic_scope}

Keywords:
{", ".join(idea.keywords)}

Generate exactly eight targeted search queries,
one for each research category.
""".strip()

    def generate_queries(self, idea: IdeaExtractResponse):

        client = self._get_client()

        prompt = self._build_prompt(idea)

        max_retries = 2
        backoff_seconds = [1.5, 3.0]
        response = None
        models = [self.model_name]
        if self.fallback_model_name and self.fallback_model_name != self.model_name:
            models.append(self.fallback_model_name)

        for model_idx, model in enumerate(models):
            for attempt in range(max_retries + 1):
                try:

                    response = client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=SearchQueries,
                            temperature=0.3,
                        ),
                    )
                    break

                except APIError as exc:

                    if _is_transient_error(exc):
                        if attempt < max_retries:
                            time.sleep(backoff_seconds[attempt])
                            continue
                        if model_idx + 1 < len(models):
                            break
                    raise RuntimeError(
                        f"Gemini query generation API error: {exc}"
                    ) from exc

                except Exception as exc:

                    if _is_transient_error(exc):
                        if attempt < max_retries:
                            time.sleep(backoff_seconds[attempt])
                            continue
                        if model_idx + 1 < len(models):
                            break
                    raise RuntimeError(
                        f"Unexpected Gemini query generation error: {exc}"
                    ) from exc
            if response is not None:
                break

        if response is None or not response.text:

            raise RuntimeError(
                "Gemini returned an empty query-generation response."
            )

        try:

            raw_data = json.loads(response.text)

            validated = SearchQueries.model_validate(raw_data)

            queries = validated.model_dump()

            # Ensure all generated queries contain text.
            for category, query in queries.items():

                if not query or not query.strip():

                    raise ValueError(
                        f"Gemini generated an empty query for {category}."
                    )

                queries[category] = query.strip()

            return queries

        except (json.JSONDecodeError, ValidationError, ValueError) as exc:

            raise RuntimeError(
                f"Invalid Gemini query-generation response: {exc}"
            ) from exc


def generate_fallback_queries(idea: IdeaExtractResponse):

    """
    Fallback query generation.

    Used only if Gemini fails to generate research queries.
    Generates one query for each of the eight categories.
    """

    industry = idea.industry
    problem = idea.problem
    solution = idea.solution
    audience = idea.target_audience
    geography = idea.geographic_scope or "Global"

    keywords = (
        ", ".join(idea.keywords)
        if idea.keywords
        else industry
    )

    return {

        "competitors": (
            f"Companies and startups offering solutions similar to "
            f"{solution} for {problem} in {industry} in {geography}"
        ),

        "similar_products": (
            f"Existing products platforms and alternatives for "
            f"{solution} addressing {problem} in {geography}"
        ),

        "market_size": (
            f"{industry} market size TAM SAM SOM industry reports "
            f"statistics in {geography}"
        ),

        "market_growth": (
            f"{industry} market growth rate CAGR future projections "
            f"growth drivers in {geography}"
        ),

        "market_trends": (
            f"Market trends growth and innovation in {industry} "
            f"related to {keywords} in {geography}"
        ),

        "customer_demand": (
            f"Customer demand pain points and needs of {audience} "
            f"related to {problem} in {geography}"
        ),

        "customer_segments": (
            f"Customer segments demographics purchasing behaviour "
            f"and willingness to pay for {solution} in {geography}"
        ),

        "market_gaps": (
            f"Unmet needs underserved customers and limitations "
            f"of existing solutions in {industry} related to "
            f"{problem} in {geography}"
        )
    }


gemini_query_generator = GeminiQueryGenerator()
