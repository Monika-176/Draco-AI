from typing import List, Optional
from pydantic import BaseModel, Field


class MVPOverview(BaseModel):
    description: str = Field(..., description="Brief description of the proposed MVP")
    primary_problem: str = Field(..., description="Primary customer problem solved by the MVP")
    target_users: List[str] = Field(
        default_factory=list,
        description="Primary target user segments for the initial release",
    )


class MVPFeatureItem(BaseModel):
    name: str = Field(..., description="Concise feature name")
    description: str = Field(..., description="What the feature does in the MVP")
    why_needed: str = Field(..., description="Why this feature is needed for the release")
    solves_problem: str = Field(..., description="Specific customer problem it resolves")
    priority: str = Field(..., description="Must-Have, Should-Have, or Nice-to-Have")


class MVPRecommendationOutput(BaseModel):
    mvp_overview: MVPOverview
    must_have_features: List[MVPFeatureItem] = Field(default_factory=list)
    should_have_features: List[MVPFeatureItem] = Field(default_factory=list)
    nice_to_have_features: List[MVPFeatureItem] = Field(default_factory=list)
    competitor_differentiation: List[str] = Field(
        default_factory=list,
        description="How the MVP differentiates and addresses competitor gaps",
    )
    development_recommendations: List[str] = Field(
        default_factory=list,
        description="Practical build sequence focused on a realistic first release",
    )
    limitations: List[str] = Field(
        default_factory=list,
        description="Assumptions, caveats, and items requiring user validation",
    )