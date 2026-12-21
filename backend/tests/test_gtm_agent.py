
"""Manual live-API verification script (not an offline pytest unit test).
Run directly with: python -m tests.test_gtm_agent
"""

import json
from dotenv import load_dotenv
# Load environment variables before importing the GTM agent
load_dotenv()
from app.schemas.idea_schema import IdeaExtractResponse
from app.agents.gtm_strategy_agent import gtm_strategy_agent



# Sample startup idea
sample_idea = IdeaExtractResponse(
    startup_name="FarmConnect",
    problem="Farmers struggle to reach customers directly and often depend on intermediaries, reducing their profits.",
    solution="An online platform connecting farmers directly with consumers and retailers.",
    target_audience="Small and medium-scale farmers, households and retailers",
    industry="Agriculture and Agritech",
    business_model="Commission-based marketplace",
    keywords=["Agriculture", "Farmers", "Marketplace", "Direct sales"],
    geographic_scope="India"
)


if __name__ == "__main__":

    print("\nStarting GTM Strategy Analysis...\n")

    result = gtm_strategy_agent.run_gtm_research(
        idea=sample_idea,
        geographic_scope="India"
    )

    print("\n========== GTM RESEARCH ==========\n")

    print(json.dumps(result, indent=4, default=str))

    if result.get("gtm_strategy"):
        print("\nGTM STRATEGY GENERATED SUCCESSFULLY!")

    else:
        print("\nGTM STRATEGY GENERATION FAILED.")
        print("Errors:", result.get("errors"))
