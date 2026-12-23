# market_research_agent.py
# Coordinates Tavily market research and Gemini-powered
# market opportunity and customer segmentation analysis.

import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from tavily import TavilyClient

_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)

from app.schemas.idea_schema import IdeaExtractResponse
from app.services.query_generator import (
    gemini_query_generator,
    generate_fallback_queries,
)
from app.services.market_analysis_service import (
    gemini_market_analyzer,
)


def _refresh_env():
    load_dotenv(dotenv_path=_BACKEND_ENV if _BACKEND_ENV.exists() else None, override=False)


def create_tavily_client():
    _refresh_env()
    api_key = os.getenv("TAVILY_API_KEY", "").strip()

    if not api_key or api_key in ("your_tavily_key", "your_tavily_api_key_here"):
        raise ValueError("TAVILY_API_KEY is missing or not configured.")

    return TavilyClient(api_key=api_key)


def search_web(query, client):
    _refresh_env()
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

    raw_results = response.get("results", [])

    cleaned_results = []

    for item in raw_results:

        cleaned_results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
            "score": item.get("score")
        })

    return cleaned_results


def run_market_research(
    idea: IdeaExtractResponse,
    geographic_scope: str = None
):

    # Determine the geographic scope.
    scope = (
        geographic_scope
        or idea.geographic_scope
        or "Global"
    ).strip()

    # -------------------------------------------------
    # STEP 1: Generate search queries using Gemini
    # -------------------------------------------------

    query_generation_method = "Gemini"
    query_generation_error = None

    try:

        queries = gemini_query_generator.generate_queries(idea)

    except Exception as error:

        query_generation_method = "Fallback"
        query_generation_error = str(error)

        queries = generate_fallback_queries(idea)


    # -------------------------------------------------
    # STEP 2: Create Tavily client
    # -------------------------------------------------

    client = create_tavily_client()


    # -------------------------------------------------
    # STEP 3: Perform searches for each category
    # -------------------------------------------------

    research = {}
    errors = []

    if query_generation_error:

        errors.append({
            "category": "query_generation",
            "message": query_generation_error
        })

    for category, query in queries.items():

        try:

            results = search_web(query, client)

            research[category] = results

        except Exception as error:

            # A failed category should not stop
            # the remaining research searches.

            research[category] = []

            errors.append({
                "category": category,
                "message": str(error)
            })


    # -------------------------------------------------
    # STEP 4: Deduplicate source URLs
    # -------------------------------------------------

    sources_by_url = {}

    for category_results in research.values():

        for result in category_results:

            url = result.get("url")

            if url and url not in sources_by_url:

                sources_by_url[url] = {
                    "title": result.get("title", ""),
                    "url": url
                }


    # -------------------------------------------------
    # STEP 5: Prepare market research response
    # -------------------------------------------------

    output = {

        "searched_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "query_generation_method": query_generation_method,

        "search_queries": queries,

        "research": research,

        "sources": list(sources_by_url.values()),

        "errors": errors,

        "note": (
            "Search results provide research evidence and "
            "do not represent verified market-size estimates "
            "or a final startup-success score."
        )
    }


    # -------------------------------------------------
    # STEP 6: Analyse market opportunity using Gemini
    # -------------------------------------------------

    market_opportunity = None
    market_analysis_error = None

    try:

        market_opportunity = (
            gemini_market_analyzer.analyze_market_opportunity(
                idea=idea,
                market_research=output,
                geographic_scope=scope
            )
        )

        market_opportunity = market_opportunity.model_dump()

    except Exception as error:

        market_analysis_error = str(error)

        errors.append({
            "category": "market_analysis",
            "message": market_analysis_error
        })


    # -------------------------------------------------
    # STEP 7: Add market opportunity to final output
    # -------------------------------------------------

    output["geographic_scope"] = scope

    output["market_opportunity"] = market_opportunity

    output["market_analysis_error"] = market_analysis_error

    return output