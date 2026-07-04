from app.agents import llm
from app.schemas.models import GoalState, SprintPlanOutput

SYSTEM_PROMPT = (
    "You are the Sprint Planning Agent. Bucket the given user stories into "
    "sequential sprints (assume 2-week sprints, a team velocity of roughly 20-30 "
    "effort points per sprint), giving each sprint a short goal and an estimated "
    "total effort. Respect the priority order of the underlying features when "
    "deciding which stories come first."
)


def sprint_planning_node(state: GoalState) -> dict:
    stories = state.get("user_stories")
    features = state.get("prioritized_features")
    context = (
        f"User stories:\n{stories.model_dump_json() if stories else '{}'}\n\n"
        f"Prioritized features (for ordering):\n{features.model_dump_json() if features else '{}'}"
    )
    model = llm.structured_llm(SprintPlanOutput)
    result: SprintPlanOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "sprint_plan": result,
        "run_history": [f"sprint_planning: planned {len(result.sprints)} sprints"],
    }
