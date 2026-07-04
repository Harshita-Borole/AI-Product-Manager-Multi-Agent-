from app.agents import llm
from app.schemas.models import GoalPlan, GoalState

SYSTEM_PROMPT = (
    "You are the Goal Manager / Planner for an AI Product Manager system. "
    "Given a raw, possibly messy product idea, restate it clearly, define 3-6 "
    "measurable success criteria for a good PRD run, and list any open questions "
    "worth flagging before deeper analysis begins."
)


def goal_manager_node(state: GoalState) -> dict:
    idea = state["idea"]
    model = llm.structured_llm(GoalPlan)
    plan: GoalPlan = model.invoke([("system", SYSTEM_PROMPT), ("human", idea)])
    return {
        "plan": plan,
        "approval_status": "pending",
        "revision_count": 0,
        "run_history": ["goal_manager: planned run and set success criteria"],
    }
