from fastapi import APIRouter, HTTPException

from app.agents.advisor_agent import run_conversational_advisor
from app.agents.competitor_agent import analyze_competitors
from app.agents.gtm_strategy_agent import gtm_strategy_agent
from app.agents.market_research_agent import run_market_research
from app.agents.mvp_feature_agent import recommend_mvp_features
from app.agents.swot_risk_agent import analyze_swot_risks
from app.schemas.swot_schema import AgentError, SwotRiskAnalysis

from app.schemas.idea_schema import (
    AdvisorChatRequest,
    AdvisorChatResponse,
    CombinedIdeaExtractResponse,
    IdeaExtractRequest,
)

from app.services.llm_service import (
    LLMServiceError,
    gemini_extractor,
)


router = APIRouter(
    prefix="/api/ideas",
    tags=["Idea Extraction"],
)


@router.post(
    "/extract",
    response_model=CombinedIdeaExtractResponse,
    summary="Extract startup idea and run market research, opportunity, competitor, MVP feature, GTM strategy, and SWOT/risk analysis",
)
def extract_startup_idea(payload: IdeaExtractRequest):

    # =============================================
    # STEP 1: Extract startup idea using Gemini
    # =============================================

    try:

        extracted_idea = gemini_extractor.extract_idea(payload)

    except LLMServiceError as exc:

        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        ) from exc


    # Determine geographic scope.

    if payload.geographic_scope:
        extracted_idea.geographic_scope = payload.geographic_scope

    scope = (
        extracted_idea.geographic_scope or "Global"
    )


    # =============================================
    # STEP 2: Market Research + Market Opportunity
    # Karen's expanded agent
    # =============================================

    market_research = None
    market_opportunity = None
    research_output = None

    research_error = None
    market_opportunity_error = None

    try:

        research_output = run_market_research(
            idea=extracted_idea,
            geographic_scope=scope,
        )

        # Extract Gemini market opportunity analysis.

        market_opportunity = research_output.get(
            "market_opportunity"
        )

        market_opportunity_error = research_output.get(
            "market_analysis_error"
        )

        # Keep only fields defined in MarketResearchResponse.

        market_research = {
            "searched_at": research_output["searched_at"],
            "query_generation_method": research_output[
                "query_generation_method"
            ],
            "search_queries": research_output["search_queries"],
            "research": research_output["research"],
            "sources": research_output["sources"],
            "errors": research_output["errors"],
            "note": research_output["note"],
        }

    except Exception:

        research_error = "Market research could not be completed. Check server configuration, API keys, and logs."


    # =============================================
    # STEP 3: Monika's Competitor Discovery Agent
    # =============================================

    competitor_analysis = None
    competitor_error = None

    try:

        competitor_analysis = analyze_competitors(
            extracted_idea=extracted_idea,
            market_context=market_opportunity,
        )

        if competitor_analysis.get("status") in (
            "error",
            "partial",
            "no_results"
        ):

            competitor_error = (
                "Competitor analysis is incomplete; "
                "review its errors and limitations."
                if competitor_analysis["status"] != "no_results"
                else
                "No supported competitors were found in "
                "the available search evidence."
            )

    except Exception:

        competitor_error = "Competitor analysis could not be completed. Check server configuration, API keys, and logs."


    # =============================================
    # STEP 4: MVP Feature Recommendation Agent
    # =============================================

    mvp_recommendations = None
    mvp_error = None

    try:

        mvp_context = research_output if research_output is not None else market_opportunity

        mvp_recommendations = recommend_mvp_features(
            extracted_idea=extracted_idea,
            market_context=mvp_context,
            competitor_analysis=competitor_analysis,
        )

        if mvp_recommendations.get("status") == "error":

            errors_list = mvp_recommendations.get("errors") or []
            mvp_error = (
                errors_list[0].get("message")
                if errors_list and isinstance(errors_list[0], dict)
                else "MVP feature recommendations could not be generated."
            )

    except Exception:

        mvp_error = "MVP feature recommendations could not be completed. Check server configuration, API keys, and logs."


    # =============================================
    # STEP 5: Karen's GTM Strategy Agent
    # =============================================

    gtm_strategy = None
    gtm_error = None

    try:

        gtm_output = gtm_strategy_agent.run_gtm_research(
            idea=extracted_idea,
            geographic_scope=scope,
            market_opportunity=market_opportunity,
            competitor_analysis=competitor_analysis,
        )

        gtm_strategy = gtm_output.get("gtm_strategy")
        gtm_error = gtm_output.get("gtm_analysis_error")

        if not gtm_error and gtm_output.get("errors"):
            details = "; ".join(
                f"{err.get('category', 'error')}: {err.get('message')}"
                for err in gtm_output["errors"]
                if isinstance(err, dict) and err.get("message")
            )
            gtm_error = (
                f"GTM strategy generation is incomplete ({details})."
                if details
                else "GTM strategy generation is incomplete; review its errors and limitations."
            )

    except Exception:

        gtm_error = "GTM strategy generation could not be completed. Check server configuration, API keys, and logs."


    # =============================================
    # STEP 6: Monika's SWOT & Risk Analysis Agent
    # =============================================

    try:
        swot_risk_analysis = analyze_swot_risks(
            extracted_idea, research_output, competitor_analysis
        )
    except Exception:
        swot_risk_analysis = SwotRiskAnalysis(
            status="error",
            errors=[AgentError(stage="swot_analysis", message="SWOT analysis could not be completed.")],
        )


    # =============================================
    # STEP 7: Return combined response
    # =============================================

    return CombinedIdeaExtractResponse(
        swot_risk_analysis=swot_risk_analysis,

        idea=extracted_idea,

        market_research=market_research,

        research_error=research_error,

        market_opportunity=market_opportunity,

        market_opportunity_error=market_opportunity_error,

        competitor_analysis=competitor_analysis,

        competitor_error=competitor_error,

        mvp_recommendations=mvp_recommendations,

        mvp_error=mvp_error,

        gtm_strategy=gtm_strategy,

        gtm_error=gtm_error,
    )


@router.post(
    "/advise",
    response_model=AdvisorChatResponse,
    summary="Ask follow-up strategic questions grounded in the startup analysis",
)
def advise_on_startup_idea(payload: AdvisorChatRequest):
    result = run_conversational_advisor(
        message=payload.message,
        context=payload.context,
        history=[turn.model_dump() for turn in payload.history],
    )
    return AdvisorChatResponse(**result)