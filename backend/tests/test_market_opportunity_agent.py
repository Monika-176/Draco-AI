
"""Manual live-API verification script (not an offline pytest unit test).
Run directly with: python -m tests.test_market_opportunity_agent
"""

import json
from dotenv import load_dotenv

load_dotenv()

from app.schemas.idea_schema import IdeaExtractResponse
from app.agents.market_research_agent import run_market_research


# Sample startup idea
sample_idea = IdeaExtractResponse(
    startup_name="FarmConnect",
    problem="Farmers struggle to reach customers directly and often depend on intermediaries, reducing their profits.",
    solution="An online platform connecting farmers directly with consumers and retailers.",
    target_audience="Small and medium-scale farmers, households and retailers",
    industry="Agriculture and Agritech",
    business_model="Commission-based marketplace",
    keywords=[
        "Agriculture",
        "Farmers",
        "Marketplace",
        "Direct sales"
    ],
    geographic_scope="India"
)


def run_market_opportunity_check():

    print("\nStarting Market Opportunity Analysis...\n")

    try:
        result = run_market_research(
            idea=sample_idea,
            geographic_scope="India"
        )

        print(json.dumps(result, indent=4, default=str))

        if result.get("market_opportunity"):
            print("\nMARKET OPPORTUNITY ANALYSIS GENERATED SUCCESSFULLY!")

        else:
            print("\nMARKET OPPORTUNITY ANALYSIS FAILED!")
            print("Error:", result.get("market_analysis_error"))

    except Exception as e:
        print("\nTEST FAILED!")
        print("Error:", str(e))


if __name__ == "__main__":
    run_market_opportunity_check()
