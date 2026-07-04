from app.agents import llm
from app.schemas.models import GoalState, RoadmapOutput

SYSTEM_PROMPT = (
    "You are the Roadmap Generation Agent. Group the prioritized features into "
    "sequential timeline phases (e.g. MVP, Fast Follow, Later), each with a "
    "timeframe, the feature ids included, and key milestones."
)


def roadmap_node(state: GoalState) -> dict:
    features = state.get("prioritized_features")
    sprints = state.get("sprint_plan")
    context = (
        f"Prioritized features:\n{features.model_dump_json() if features else '{}'}\n\n"
        f"Sprint plan:\n{sprints.model_dump_json() if sprints else '{}'}"
    )
    model = llm.structured_llm(RoadmapOutput)
    result: RoadmapOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "roadmap": result,
        "run_history": [f"roadmap: produced {len(result.phases)} roadmap phases"],
    }
