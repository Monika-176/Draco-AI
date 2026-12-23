import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai
from google.genai import types

_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

from app.services.gtm_strategy_service import gemini_gtm_analyzer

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
            "high demand",
            "unavailable",
            "overloaded",
            "resource_exhausted",
            "rate limit",
            "temporarily",
            "deadline exceeded",
        )
    )


class GTMStrategyAgent:

    def __init__(self):
        self._refresh_config()

    def _refresh_config(self):
        load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        self.fallback_model_name = os.getenv("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip() or DEFAULT_FALLBACK_MODEL

    def _get_gemini_client(self):
        self._refresh_config()
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY is missing or not configured.")

        return genai.Client(api_key=self.api_key)

    def _get_tavily_client(self):
        load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)
        api_key = os.getenv("TAVILY_API_KEY", "").strip()

        if not api_key or api_key in ("your_tavily_key", "your_tavily_api_key_here"):
            raise ValueError("TAVILY_API_KEY is missing or not configured.")

        return TavilyClient(api_key=api_key)

    def _generate_with_retry(self, client, prompt):
        max_retries = 2
        backoff_seconds = [1.5, 3.0]
        last_exc = None
        models = [self.model_name]
        if self.fallback_model_name and self.fallback_model_name != self.model_name:
            models.append(self.fallback_model_name)

        for model_idx, model in enumerate(models):
            for attempt in range(max_retries + 1):
                try:
                    return client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            temperature=0.2,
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

        raise RuntimeError(f"GTM query generation failed after retries: {last_exc}")

    def _generate_queries(self, idea, geographic_scope):
        """
        Use Gemini to generate GTM-specific research queries.
        """

        idea_data = (
            idea.model_dump()
            if hasattr(idea, "model_dump")
            else idea
        )

        prompt = f"""
You are a market research query generator.

Generate five specific web search queries for researching the
Go-To-Market strategy of this startup.

STARTUP IDEA:
{json.dumps(idea_data, indent=2, default=str)}

GEOGRAPHIC SCOPE:
{geographic_scope}

Generate exactly these five categories:

1. pricing_models
2. marketing_channels
3. customer_acquisition
4. launch_strategies
5. strategic_partnerships

Requirements:
- Make every query relevant to the startup's industry.
- Consider its target customers and geographic scope.
- Focus on practical GTM strategies and relevant industry examples.
- Avoid generic queries.
- Return only valid JSON.
- Each category must have one search query string.

Expected JSON structure:
{{
    "pricing_models": "...",
    "marketing_channels": "...",
    "customer_acquisition": "...",
    "launch_strategies": "...",
    "strategic_partnerships": "..."
}}
"""

        client = self._get_gemini_client()
        response = self._generate_with_retry(client, prompt)
        queries = json.loads(response.text)

        expected_categories = [
            "pricing_models",
            "marketing_channels",
            "customer_acquisition",
            "launch_strategies",
            "strategic_partnerships"
        ]

        if not all(
            isinstance(queries.get(category), str)
            and queries[category].strip()
            for category in expected_categories
        ):
            raise ValueError(
                "Gemini returned incomplete GTM search queries."
            )

        return {
            category: queries[category].strip()
            for category in expected_categories
        }

    def _generate_fallback_queries(self, idea, geographic_scope):
        """
        Generate focused fallback queries if Gemini query generation fails.
        """

        idea_data = (
            idea.model_dump()
            if hasattr(idea, "model_dump")
            else idea
        )

        industry = idea_data.get(
            "industry",
            "general industry"
        )

        solution = idea_data.get(
            "solution",
            "the proposed product"
        )

        target_audience = idea_data.get(
            "target_audience",
            "potential customers"
        )

        return {
            "pricing_models": (
                f"Pricing models for {industry} startups "
                f"offering {solution} in {geographic_scope}"
            ),

            "marketing_channels": (
                f"Best marketing channels to reach {target_audience} "
                f"for an {industry} startup in {geographic_scope}"
            ),

            "customer_acquisition": (
                f"Customer acquisition strategies for {industry} "
                f"startups targeting {target_audience} "
                f"in {geographic_scope}"
            ),

            "launch_strategies": (
                f"Go-to-market and product launch strategies "
                f"for {industry} startups in {geographic_scope}"
            ),

            "strategic_partnerships": (
                f"Strategic partnership opportunities for "
                f"{industry} startups in {geographic_scope}"
            )
        }

    def _search_web(self, query, client):
        """
        Search the web using Tavily.
        """
        try:
            max_results = max(1, int(os.getenv("MAX_RESULTS_PER_QUERY", "5").strip() or "5"))
        except ValueError:
            max_results = 5

        response = client.search(
            query=query,
            search_depth=os.getenv("SEARCH_DEPTH", "advanced"),
            max_results=max_results,
            include_answer=False
        )

        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score")
            })

        return results

    def run_gtm_research(
        self,
        idea,
        geographic_scope=None,
        market_opportunity=None,
        competitor_analysis=None
    ):
        """
        Coordinate GTM research and Gemini strategy analysis.
        """

        scope = (
            geographic_scope
            or getattr(idea, "geographic_scope", None)
            or "Global"
        )

        errors = []
        query_generation_method = "Gemini"

        # Step 1: Generate GTM research queries

        try:
            queries = self._generate_queries(
                idea,
                scope
            )

        except Exception as error:
            query_generation_method = "Fallback"

            errors.append({
                "category": "query_generation",
                "message": str(error)
            })

            queries = self._generate_fallback_queries(
                idea,
                scope
            )

        # Step 2: Initialize Tavily

        research = {}

        try:
            client = self._get_tavily_client()

        except Exception as error:
            err_msg = str(error)
            return {
                "geographic_scope": scope,
                "query_generation_method": query_generation_method,
                "search_queries": queries,
                "research": {},
                "sources": [],
                "gtm_strategy": None,
                "gtm_analysis_error": err_msg,
                "errors": errors + [{
                    "category": "tavily_client",
                    "message": err_msg
                }]
            }

        # Step 3: Search all five GTM categories

        for category, query in queries.items():

            try:
                research[category] = self._search_web(
                    query,
                    client
                )

            except Exception as error:
                research[category] = []

                errors.append({
                    "category": category,
                    "message": str(error)
                })

        # Step 4: Collect unique sources

        sources_by_url = {}

        for category_results in research.values():

            for result in category_results:

                url = result.get("url")

                if url and url not in sources_by_url:
                    sources_by_url[url] = {
                        "title": result.get("title", ""),
                        "url": url
                    }

        # Step 5: Prepare research context

        gtm_research = {
            "geographic_scope": scope,
            "query_generation_method": query_generation_method,
            "search_queries": queries,
            "research": research,
            "sources": list(sources_by_url.values()),
            "errors": errors
        }

        # Step 6: Generate GTM strategy using Gemini

        gtm_strategy = None
        gtm_analysis_error = None

        try:
            gtm_strategy = gemini_gtm_analyzer.analyze_gtm_strategy(
                idea=idea,
                gtm_research=gtm_research,
                geographic_scope=scope,
                market_opportunity=market_opportunity,
                competitor_analysis=competitor_analysis
            )

            gtm_strategy = gtm_strategy.model_dump()

        except Exception as error:
            gtm_analysis_error = str(error)

            errors.append({
                "category": "gtm_analysis",
                "message": gtm_analysis_error
            })

        # Step 7: Return complete result

        gtm_research["gtm_strategy"] = gtm_strategy
        gtm_research["gtm_analysis_error"] = gtm_analysis_error

        return gtm_research


# Create GTM agent instance

gtm_strategy_agent = GTMStrategyAgent()