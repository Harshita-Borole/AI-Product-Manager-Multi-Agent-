from app.agents import llm
from app.schemas.models import GoalState, RiskAnalysisOutput

SYSTEM_PROMPT = (
    "You are the Risk Analysis Agent. Review the features, sprint plan, and "
    "market research to flag technical, market, and timeline risks. Each risk "
    "should reference the feature id or sprint number it relates to, have a "
    "severity, and a concrete mitigation."
)


def risk_analysis_node(state: GoalState) -> dict:
    features = state.get("prioritized_features")
    sprints = state.get("sprint_plan")
    market = state.get("market_research")
    context = (
        f"Prioritized features:\n{features.model_dump_json() if features else '{}'}\n\n"
        f"Sprint plan:\n{sprints.model_dump_json() if sprints else '{}'}\n\n"
        f"Market research:\n{market.model_dump_json() if market else '{}'}"
    )
    model = llm.structured_llm(RiskAnalysisOutput)
    result: RiskAnalysisOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "risks": result,
        "run_history": [f"risk_analysis: flagged {len(result.risks)} risks"],
    }
