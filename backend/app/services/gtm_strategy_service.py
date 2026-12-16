
import json
import os
import time

from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import ValidationError

from app.schemas.gtm_strategy_schema import GTMStrategyResponse


class GeminiGTMAnalyzer:

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

    def _get_client(self):
        return genai.Client(api_key=self.api_key)

    def _prepare_research_context(self, gtm_research):
        """
        Prepare Tavily research results for Gemini.
        """

        research = gtm_research.get("research", {})
        context = {}
        valid_urls = set()

        for category, results in research.items():
            context[category] = []

            for result in results[:5]:
                url = result.get("url", "")

                if url:
                    valid_urls.add(url)

                context[category].append({
                    "title": result.get("title", ""),
                    "url": url,
                    "content": result.get("content", "")[:1500]
                })

        return context, valid_urls

    def _build_prompt(
        self,
        idea,
        research_context,
        geographic_scope,
        market_opportunity=None,
        competitor_analysis=None
    ):
        """
        Build the prompt for GTM strategy generation.
        """

        idea_data = (
            idea.model_dump()
            if hasattr(idea, "model_dump")
            else idea
        )

        if hasattr(market_opportunity, "model_dump"):
            market_opportunity = market_opportunity.model_dump()

        if hasattr(competitor_analysis, "model_dump"):
            competitor_analysis = competitor_analysis.model_dump()

        return f"""
You are a Go-To-Market (GTM) strategy analyst helping startup founders
plan how to introduce their products to the market and acquire customers.

STARTUP IDEA:
{json.dumps(idea_data, indent=2, default=str)}

GEOGRAPHIC SCOPE:
{geographic_scope}

MARKET OPPORTUNITY AND CUSTOMER SEGMENTATION:
{json.dumps(market_opportunity, indent=2, default=str)}

COMPETITOR ANALYSIS:
{json.dumps(competitor_analysis, indent=2, default=str)}

TAVILY GTM RESEARCH:
{json.dumps(research_context, indent=2, default=str)}

YOUR TASK:
Generate a practical Go-To-Market strategy for this startup.

Include the following:

1. MARKET POSITIONING
- Explain how the startup should position its product.
- Identify its target market.
- Suggest meaningful differentiation.

2. VALUE PROPOSITION
- Identify the core value offered to customers.
- Explain the customer benefits.
- Identify the pain points addressed.

3. PRICING STRATEGY
- Recommend a suitable pricing model.
- Explain why it is appropriate.
- Include relevant pricing considerations.
- Do not invent specific prices or financial figures.

4. MARKETING CHANNELS
- Recommend suitable marketing channels.
- Explain how each channel can reach the target customers.
- Consider the startup's industry, geography and audience.

5. CUSTOMER ACQUISITION
- Suggest practical ways to acquire initial customers.
- Identify the customer groups each strategy targets.

6. LAUNCH STRATEGY
- Divide the launch into:
  a. Pre-launch
  b. Launch
  c. Post-launch
- Include practical activities and objectives for each phase.

7. STRATEGIC PARTNERSHIPS
- Identify relevant types of partners.
- Explain their purpose and potential benefits.

8. SUCCESS METRICS
- Suggest measurable indicators to evaluate GTM performance.
- Explain what each metric measures.
- Do not invent benchmark values.

IMPORTANT RULES:
- Tailor all recommendations to the given startup idea.
- Use the provided market opportunity and competitor analysis
  when available. Do not assume missing information.
- Use Tavily research as supporting evidence.
- Clearly distinguish research evidence from strategic recommendations.
- Never invent statistics, market facts, prices or source URLs.
- Use only URLs present in the supplied Tavily research.
- If sufficient evidence is unavailable, mention the limitation.
- Do not repeat the entire market research or competitor analysis.
- Return only valid structured JSON matching the response schema.
"""

    def _generate_with_retry(self, client, prompt):
        """
        Generate a response with retries for temporary API errors.
        """

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=GTMStrategyResponse,
                        temperature=0.2
                    )
                )

                return response.text

            except APIError as error:
                if attempt == 2:
                    raise

                error_message = str(error).lower()

                temporary_error = (
                    "503" in error_message
                    or "unavailable" in error_message
                    or "high demand" in error_message
                )

                if not temporary_error:
                    raise

                time.sleep(2 * (attempt + 1))

        raise RuntimeError("Gemini generation failed after retries.")

    def _filter_source_urls(self, response, valid_urls):
        """
        Remove URLs that were not present in Tavily research.
        """

        response.sources = [
            url for url in response.sources
            if url in valid_urls
        ]

        for channel in response.marketing_channels:
            channel.source_urls = [
                url for url in channel.source_urls
                if url in valid_urls
            ]

        for strategy in response.customer_acquisition:
            strategy.source_urls = [
                url for url in strategy.source_urls
                if url in valid_urls
            ]

        for partnership in response.strategic_partnerships:
            partnership.source_urls = [
                url for url in partnership.source_urls
                if url in valid_urls
            ]

        # Add a limitation if no research sources were available.
        if not valid_urls:
            response.limitations.append(
                "No valid Tavily research sources were available. "
                "Recommendations are primarily AI-generated."
            )

        return response

    def analyze_gtm_strategy(
        self,
        idea,
        gtm_research,
        geographic_scope=None,
        market_opportunity=None,
        competitor_analysis=None
    ):
        """
        Generate a structured GTM strategy using Gemini and Tavily research.
        """

        scope = (
            geographic_scope
            or gtm_research.get("geographic_scope")
            or getattr(idea, "geographic_scope", None)
            or "Global"
        )

        research_context, valid_urls = self._prepare_research_context(
            gtm_research
        )

        client = self._get_client()

        prompt = self._build_prompt(
            idea=idea,
            research_context=research_context,
            geographic_scope=scope,
            market_opportunity=market_opportunity,
            competitor_analysis=competitor_analysis
        )

        response_text = self._generate_with_retry(client, prompt)

        try:
            parsed_response = GTMStrategyResponse.model_validate_json(
                response_text
            )
        except (ValidationError, ValueError, json.JSONDecodeError) as error:
            raise ValueError(
                f"Failed to validate Gemini GTM response: {error}"
            ) from error

        return self._filter_source_urls(parsed_response, valid_urls)


gemini_gtm_analyzer = GeminiGTMAnalyzer()
