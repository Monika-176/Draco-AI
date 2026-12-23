"""Offline diligence and endpoint regression tests. All source passages are fictional."""
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from google import genai
from fastapi.testclient import TestClient

from app.agents import swot_risk_agent as agent
from app.main import app
from app.schemas.idea_schema import IdeaExtractResponse
from app.schemas.swot_schema import ResearchFinding, ResearchSynthesis

URL = "https://research.example/pilot"
QUOTE = "Pilot customers requested scheduled pickups before agreeing to subscribe."


def idea(name, solution):
    return IdeaExtractResponse(startup_name=name, problem="Unreliable pickups", solution=solution,
                               industry="Logistics", target_audience="Local operators",
                               geographic_scope="India", business_model="Subscription")


def research():
    return dict(research={"customer_demand": [{"url": URL, "content": QUOTE, "title": "Pilot"}]},
                sources=[], searched_at="2026-01-01", query_generation_method="fixture",
                search_queries={}, errors=[], note="Fictional test evidence")


def finding(**fields):
    return ResearchFinding(**(dict(topic="market demand", quadrant="opportunities",
                                   insight="A scheduled pickup pilot could address a stated buying condition.",
                                   action="Compare adoption with and without scheduled pickups.",
                                   quote=QUOTE, source_url=URL) | fields))


@pytest.mark.parametrize("name,solution", [
    ("FarmLink", "Aggregate smallholder harvest pickups"),
    ("RepairLoop", "Schedule returns of repairable appliances"),
])
def test_route_keeps_only_retrieved_evidence(name, solution):
    findings = [
        finding(), finding(), finding(source_url="https://invented.example/"),
        finding(quote="A passage that was never retrieved."),
        finding(insight="Revenue will grow by 75%."),
        finding(action="Expect a 35% return."),
    ]
    with (
        patch("app.routes.idea.gemini_extractor.extract_idea", return_value=idea(name, solution)),
        patch("app.routes.idea.run_market_research", return_value=research()),
        patch("app.routes.idea.analyze_competitors", return_value={"status": "no_results"}),
        patch("app.routes.idea.recommend_mvp_features", return_value={"status": "success"}),
        patch.object(agent, "_generate", return_value=ResearchSynthesis(findings=findings)) as generate,
    ):
        response = TestClient(app).post("/api/ideas/extract", json={"title": name, "description": solution})
    assert response.status_code == 200
    body = response.json()["swot_risk_analysis"]
    assert body["status"] == "success"
    assert body["findings"] == [finding().model_dump()]
    assert finding().insight in body["swot"]["opportunities"]
    assert all(body["swot"][q] for q in ("strengths", "weaknesses", "opportunities", "threats"))
    assert "invented.example" not in response.text
    assert "regulatory requirements" in " ".join(body["limitations"])
    assert generate.call_args.args[1] == {URL: [QUOTE]}


@pytest.mark.parametrize("failure", [TimeoutError(), RuntimeError("429 rate limited")])
def test_provider_failure_preserves_partial_result(failure):
    with (patch.object(agent, "_generate", side_effect=failure)):
        result = agent.analyze_swot_risks(idea("Clinic", "Schedule clinic pickups"), research(), None)
    assert result.status == "partial"
    assert {err.stage for err in result.errors} == {"synthesis"}
    assert result.risks and not result.findings
    assert all(result.swot.model_dump().values())


def test_invalid_model_response_and_input():
    sample = idea("Grid", "Schedule battery collection")
    with (patch("google.genai.Client") as client,
          patch.dict("os.environ", {"GEMINI_API_KEY": "offline"})):
        client.return_value.models.generate_content.return_value = SimpleNamespace(text='{"findings": [{}]}')
        result = agent.analyze_swot_risks(sample, research(), None)
    assert result.errors[0].stage == "synthesis"
    assert not result.findings
    assert agent.analyze_swot_risks(None, None, None).status == "error"
    assert TestClient(app).post("/api/ideas/extract", json={"title": " ", "description": ""}).status_code == 422


def test_all_topics_and_quadrants_required_for_success():
    quadrants = ["strengths", "weaknesses", "opportunities", "threats"]
    findings = [finding(topic=topic, insight=f"Test {topic} against the pilot.",
                        quadrant=quadrants[index % 4]) for index, topic in enumerate(agent.TOPICS)]
    with (patch.object(agent, "_generate", return_value=ResearchSynthesis(findings=findings))):
        result = agent.analyze_swot_risks(idea("Grid", "Schedule battery collection"), research(), {})
    assert result.status == "success"
    assert len(result.findings) == 9
    assert result.errors == result.limitations == []


def test_pinned_gemini_sdk_accepts_swot_schema():
    client = genai.Client(api_key="offline-test")
    reply = {"candidates": [{"content": {"parts": [{"text": '{"findings":[]}'}], "role": "model"},
                             "finishReason": "STOP"}]}
    with (patch.object(agent.GeminiIdeaExtractor, "_get_client", return_value=client),
          patch.object(client._api_client, "request", return_value=reply) as transport):
        result = agent._generate(idea("Grid", "Schedule battery collection"), {URL: [QUOTE]})
    transport.assert_called_once()
    assert result.findings == []


def test_trend_passage_survives_empty_search_hits_and_b2b_label():
    trend = "Wholesale buyers are shifting to scheduled pickups."
    row = {"url": URL, "content": trend}
    market = {"research": {"market_trends": [{}, {}, {}, row]}}
    item = finding(topic="market trends", quote=trend, insight="Test scheduled pickups for B2B buyers.")
    with (patch.object(agent, "_generate", return_value=ResearchSynthesis(findings=[item]))):
        result = agent.analyze_swot_risks(idea("Grid", "Schedule pickups"), market, {})
    assert result.findings == [item]
    assert "market trends" not in " ".join(result.limitations)
    assert all(result.swot.model_dump().values())
    assert "Baseline strategic context added for strengths, weaknesses, threats" in " ".join(result.limitations)
    assert result.status == "success"


def test_outage_keeps_cited_competitor_evidence():
    rivals = {"competitors": [{"name": "Demo", "evidence": {
        "summary": [{"source_url": URL, "quote": QUOTE}]
    }}]}
    with patch.object(agent, "_generate", side_effect=TimeoutError()):
        result = agent.analyze_swot_risks(idea("Grid", "Schedule pickups"), {}, rivals)
    assert result.status == "partial"
    assert result.findings[0].quote == QUOTE
    assert result.findings[0].source_url == URL
    assert result.findings[0].insight in result.swot.threats
    assert result.errors[0].stage == "synthesis"


def test_outage_keeps_short_valid_competitor_quote():
    short_quote = "Pickup scheduler"  # 16 chars: valid for competitor agent (>=12), <20 for _source()
    rivals = {"competitors": [{"name": "Demo", "evidence": {
        "summary": [{"source_url": URL, "quote": short_quote}]
    }}]}
    with patch.object(agent, "_generate", side_effect=TimeoutError()):
        result = agent.analyze_swot_risks(idea("Grid", "Schedule pickups"), research(), rivals)
    assert result.status == "partial"
    assert any(f.quote == short_quote for f in result.findings)
    assert result.errors[0].stage == "synthesis"


def test_action_numbers_allowed_and_paraphrased_quotes_supported():
    action_item = finding(
        insight="Piloting scheduled pickups can test buyer willingness to convert.",
        action="Interview 5 pilot customers over a 2-week trial.",
        quote="Pilot customers wanted scheduled pickups before choosing to subscribe.",
    )
    bad_url_item = finding(
        insight="An unverified external report suggests expansion.",
        source_url="https://bad-source.example/fake",
    )
    bad_stat_item = finding(
        insight="Revenue will grow by 75% after launch.",
        action="Track monthly revenue.",
    )
    with patch.object(agent, "_generate", return_value=ResearchSynthesis(
        findings=[action_item, bad_url_item, bad_stat_item]
    )):
        result = agent.analyze_swot_risks(idea("Grid", "Schedule pickups"), research(), {})
    assert result.status == "success"
    assert len(result.findings) == 1
    assert result.findings[0].action == action_item.action
    assert "bad-source.example" not in result.model_dump_json()
    assert not any("75%" in f.insight for f in result.findings)
