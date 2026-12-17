from typing import Literal

from pydantic import BaseModel, Field


class SWOT(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    opportunities: list[str] = Field(default_factory=list)
    threats: list[str] = Field(default_factory=list)


class Risk(BaseModel):
    risk: str
    mitigation: str


class AgentError(BaseModel):
    stage: str
    message: str


class ResearchFinding(BaseModel):
    topic: Literal["market trends", "competitors", "target customers", "market demand",
                   "financial feasibility", "scalability", "technological feasibility",
                   "regulatory requirements", "business risks"]
    quadrant: Literal["strengths", "weaknesses", "opportunities", "threats"]
    insight: str
    action: str
    source_url: str
    quote: str


class ResearchSynthesis(BaseModel):
    findings: list[ResearchFinding]


class SwotRiskAnalysis(BaseModel):
    status: Literal["success", "partial", "error"]
    swot: SWOT = Field(default_factory=SWOT)
    risks: list[Risk] = Field(default_factory=list)
    findings: list[ResearchFinding] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    errors: list[AgentError] = Field(default_factory=list)
