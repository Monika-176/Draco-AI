from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator
from app.schemas.swot_schema import SwotRiskAnalysis


class IdeaExtractRequest(BaseModel):
    title: str = Field(
        ...,
        min_length=2,
        max_length=120,
        description="Name or working title of the startup idea",
        examples=["FarmConnect"],
    )
    description: str = Field(
        ...,
        min_length=15,
        max_length=4000,
        description="Detailed explanation of the startup idea",
        examples=[
            "An AI-powered platform connecting farmers directly with customers."
        ],
    )
    target_audience: Optional[str] = Field(
        default=None,
        max_length=300,
        description="Intended customer segment or user base",
        examples=["Farmers and consumers"],
    )
    industry: Optional[str] = Field(
        default=None,
        max_length=150,
        description="Industry vertical or domain",
        examples=["Agriculture"],
    )
    geographic_scope: Optional[str] = Field(
        default="Global",
        max_length=150,
        description="Target geographic market or region",
        examples=["India", "Global"],
    )

    @field_validator("title", "description")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace only.")
        return cleaned

    @field_validator("target_audience", "industry", "geographic_scope")
    @classmethod
    def clean_optional_strings(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None


class IdeaExtractResponse(BaseModel):
    startup_name: str = Field(..., description="Extracted or refined startup name")
    problem: str = Field(..., description="Core real-world problem identified")
    solution: str = Field(..., description="Proposed product or service solution")
    target_audience: str = Field(..., description="Target customer segment")
    industry: str = Field(..., description="Primary industry or sector")
    business_model: str = Field(..., description="Revenue generation mechanism")
    keywords: List[str] = Field(
        default_factory=list,
        description="Relevant domain and technology keywords",
    )
    geographic_scope: str = Field(
        default="Global",
        description="Target geographic scope for market and competitor analysis",
    )


class ResearchResult(BaseModel):
    title: str
    url: str
    content: str
    score: Optional[float] = None


class ResearchSource(BaseModel):
    title: str
    url: str


class MarketResearchResponse(BaseModel):
    searched_at: str
    query_generation_method: str
    search_queries: Dict[str, str]
    research: Dict[str, List[ResearchResult]]
    sources: List[ResearchSource]
    errors: List[dict]
    note: str


class CombinedIdeaExtractResponse(BaseModel):
    idea: IdeaExtractResponse
    market_research: Optional[MarketResearchResponse] = None
    research_error: Optional[str] = None
    market_opportunity: Optional[Dict[str, Any]] = None
    market_opportunity_error: Optional[str] = None
    competitor_analysis: Optional[Dict[str, Any]] = None
    competitor_error: Optional[str] = None
    mvp_recommendations: Optional[Dict[str, Any]] = None
    mvp_error: Optional[str] = None
    gtm_strategy: Optional[Dict[str, Any]] = None
    gtm_error: Optional[str] = None
    swot_risk_analysis: Optional[SwotRiskAnalysis] = None


class AdvisorChatTurn(BaseModel):
    role: str = Field(..., description="Conversation role ('user' or 'assistant')")
    content: str = Field(..., description="Message content")


class AdvisorChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Follow-up question or prompt for the conversational advisor",
    )
    context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Startup idea and prior agent outputs (market, competitors, MVP, GTM, SWOT/risk)",
    )
    history: List[AdvisorChatTurn] = Field(
        default_factory=list,
        description="Prior turns in the current advisor conversation",
    )


class AdvisorChatResponse(BaseModel):
    status: str = Field(..., description="Execution status ('ok' or 'error')")
    reply: str = Field(..., description="Advisor response grounded in the startup context")
    suggested_followups: List[str] = Field(
        default_factory=list,
        description="Suggested follow-up questions for the founder",
    )
    errors: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Any non-fatal or execution errors encountered",
    )