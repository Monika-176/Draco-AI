
from pydantic import BaseModel, Field
from typing import Optional


class MarketPositioning(BaseModel):
    positioning_statement: str
    differentiation: list[str] = Field(default_factory=list)
    target_market: Optional[str] = None


class ValueProposition(BaseModel):
    core_value: str
    customer_benefits: list[str] = Field(default_factory=list)
    customer_pain_points_addressed: list[str] = Field(
        default_factory=list
    )


class PricingStrategy(BaseModel):
    recommended_model: str
    rationale: str
    pricing_considerations: list[str] = Field(
        default_factory=list
    )
    evidence: Optional[str] = None
    source_urls: list[str] = Field(default_factory=list)


class MarketingChannel(BaseModel):
    channel: str
    description: str
    suitability: str
    evidence: Optional[str] = None
    source_urls: list[str] = Field(default_factory=list)


class CustomerAcquisition(BaseModel):
    strategy: str
    description: str
    target_customers: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)


class LaunchPhase(BaseModel):
    phase: str
    activities: list[str] = Field(default_factory=list)
    objectives: list[str] = Field(default_factory=list)


class StrategicPartnership(BaseModel):
    partner_type: str
    purpose: str
    potential_benefits: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)


class SuccessMetric(BaseModel):
    metric: str
    purpose: str
    measurement: Optional[str] = None


class GTMStrategyResponse(BaseModel):
    industry: str
    geographic_scope: str

    market_positioning: MarketPositioning

    value_proposition: ValueProposition

    pricing_strategy: PricingStrategy

    marketing_channels: list[MarketingChannel] = Field(
        default_factory=list
    )

    customer_acquisition: list[CustomerAcquisition] = Field(
        default_factory=list
    )

    launch_strategy: list[LaunchPhase] = Field(
        default_factory=list
    )

    strategic_partnerships: list[StrategicPartnership] = Field(
        default_factory=list
    )

    success_metrics: list[SuccessMetric] = Field(
        default_factory=list
    )

    sources: list[str] = Field(default_factory=list)

    limitations: list[str] = Field(default_factory=list)
