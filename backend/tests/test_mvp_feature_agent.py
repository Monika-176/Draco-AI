from unittest.mock import patch
from fastapi.testclient import TestClient

from app.agents.mvp_feature_agent import _summarize_market_context, recommend_mvp_features
from app.main import app
from app.schemas.idea_schema import IdeaExtractResponse
from app.schemas.mvp_schema import MVPFeatureItem, MVPOverview, MVPRecommendationOutput


def _sample_idea() -> IdeaExtractResponse:
    return IdeaExtractResponse(
        startup_name="FarmConnect",
        problem="Smallholder farmers face high middleman fees and unpredictable buyers.",
        solution="Direct-to-buyer marketplace with demand forecasting and pickup slots.",
        target_audience="Smallholder farmers and local grocery buyers",
        industry="AgriTech",
        business_model="Commission per order",
        keywords=["agritech", "marketplace", "farmers"],
        geographic_scope="India",
    )


def test_recommend_mvp_features_prioritizes_and_uses_context():
    fake_output = MVPRecommendationOutput(
        mvp_overview=MVPOverview(
            description="Lean marketplace connecting local growers with verified buyers.",
            primary_problem="High intermediary margin loss on produce sales.",
            target_users=["Smallholder farmers", "Local grocery buyers"],
        ),
        must_have_features=[
            MVPFeatureItem(
                name="Direct Batch Listing & Order Matching",
                description="Farmers list available harvest lots; buyers place orders.",
                why_needed="Core transaction loop for v1 validation.",
                solves_problem="Reduces reliance on middlemen.",
                priority="Must-Have",
            )
        ],
        should_have_features=[
            MVPFeatureItem(
                name="Scheduled Pickup Windows",
                description="Coordinate collection slots to reduce spoilage.",
                why_needed="Improves fulfillment reliability.",
                solves_problem="Missed or delayed handoffs.",
                priority="Should-Have",
            )
        ],
        nice_to_have_features=[
            MVPFeatureItem(
                name="Automated Yield Forecasting",
                description="Predict harvest volume from historical sales.",
                why_needed="Helpful once transaction history accumulates.",
                solves_problem="Uncertain supply planning.",
                priority="Nice-to-Have",
            )
        ],
        competitor_differentiation=[
            "Focus on regional batch fulfillment rather than broad national catalogs."
        ],
        development_recommendations=[
            "Launch listing and order matching first, then add pickup scheduling."
        ],
        limitations=["Requires local pilot onboarding to validate buyer repeat rate."],
    )

    with patch("app.agents.mvp_feature_agent._call_gemini_mvp", return_value=fake_output):
        result = recommend_mvp_features(
            extracted_idea=_sample_idea(),
            market_context={"geographic_scope": "India", "customer_segmentation": []},
            competitor_analysis={"status": "success", "competitors": [{"name": "CropCart"}]},
        )

    assert result["status"] == "success"
    assert len(result["must_have_features"]) == 1
    assert len(result["should_have_features"]) == 1
    assert len(result["nice_to_have_features"]) == 1
    assert result["must_have_features"][0]["priority"] == "Must-Have"


def test_pipeline_endpoint_includes_mvp_recommendations_without_breaking_m2():
    client = TestClient(app)

    fake_research = {
        "searched_at": "2026-12-11T00:00:00+00:00",
        "query_generation_method": "Fallback",
        "search_queries": {"market_trends": "agritech india"},
        "research": {"market_trends": []},
        "sources": [],
        "errors": [],
        "note": "Research note",
        "geographic_scope": "India",
        "market_opportunity": {"market_opportunity": {"overview": "Growing"}},
        "market_analysis_error": None,
    }
    fake_competitors = {
        "status": "no_results",
        "startup_name": "FarmConnect",
        "competitors": [],
        "errors": [],
    }
    fake_mvp = {
        "status": "success",
        "startup_name": "FarmConnect",
        "mvp_overview": {
            "description": "Core MVP",
            "primary_problem": "Middleman margin loss",
            "target_users": ["Farmers"],
        },
        "must_have_features": [
            {
                "name": "Lot Listings",
                "description": "List harvest lots",
                "why_needed": "Core flow",
                "solves_problem": "Discovery gap",
                "priority": "Must-Have",
            }
        ],
        "should_have_features": [],
        "nice_to_have_features": [],
        "competitor_differentiation": ["Regional focus"],
        "development_recommendations": ["Build core listings first"],
        "limitations": [],
        "errors": [],
    }

    with (
        patch("app.routes.idea.gemini_extractor.extract_idea", return_value=_sample_idea()),
        patch("app.routes.idea.run_market_research", return_value=fake_research),
        patch("app.routes.idea.analyze_competitors", return_value=fake_competitors),
        patch("app.routes.idea.recommend_mvp_features", return_value=fake_mvp),
    ):
        resp = client.post(
            "/api/ideas/extract",
            json={
                "title": "FarmConnect",
                "description": "An AI-powered platform connecting farmers directly with customers.",
                "geographic_scope": "India",
            },
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["idea"]["startup_name"] == "FarmConnect"
    assert body["competitor_analysis"]["status"] == "no_results"
    assert body["mvp_recommendations"]["status"] == "success"
    assert body["mvp_error"] is None


def test_summarize_market_context_preserves_current_schema_fields():
    summary = _summarize_market_context({
        "industry": "AgriTech",
        "geographic_scope": "India",
        "market_size": {
            "tam": {
                "value": "$10B",
                "year": "2025",
                "geography": "India",
                "notes": "Total addressable agriculture marketplace demand",
            }
        },
        "trends": [
            {
                "trend": "Direct farm-to-consumer adoption",
                "description": "Urban buyers increasingly purchase directly from growers.",
            }
        ],
        "customer_segments": [
            {
                "name": "Smallholder farmers",
                "description": "Regional produce growers seeking reliable buyers.",
                "needs": ["Predictable orders"],
                "pain_points": ["High intermediary commissions"],
            }
        ],
        "primary_target_segments": ["Smallholder farmers"],
        "secondary_target_segments": ["Local restaurants"],
        "limitations": ["Estimates require local validation."],
    })

    assert summary["customer_segments"][0]["segment"] == "Smallholder farmers"
    assert summary["customer_segments"][0]["pain_points"] == ["High intermediary commissions"]
    assert summary["trends"][0]["trend"] == "Direct farm-to-consumer adoption"
    assert summary["market_size"]["tam"]["value"] == "$10B"
    assert summary["primary_target_segments"] == ["Smallholder farmers"]
    assert summary["secondary_target_segments"] == ["Local restaurants"]
    assert summary["limitations"] == ["Estimates require local validation."]