from app.agents import llm
from app.schemas.models import GoalState, RequirementAnalysisOutput

SYSTEM_PROMPT = (
    "You are the Requirement Analysis Agent. Extract concrete functional and "
    "non-functional requirements from the product idea and success criteria. "
    "Assign each requirement a stable id (FR-1, FR-2, ... for functional; "
    "NFR-1, NFR-2, ... for non-functional). Note any assumptions you had to make."
)


def requirement_analysis_node(state: GoalState) -> dict:
    idea = state["idea"]
    plan = state.get("plan")
    context = f"Idea: {idea}\nSuccess criteria: {plan.success_criteria if plan else []}"
    model = llm.structured_llm(RequirementAnalysisOutput)
    result: RequirementAnalysisOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "requirements": result,
        "run_history": [f"requirement_analysis: extracted {len(result.requirements)} requirements"],
    }
