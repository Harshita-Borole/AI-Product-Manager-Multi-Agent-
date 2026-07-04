from app.agents import llm
from app.schemas.models import GoalState, UserStoryOutput

SYSTEM_PROMPT = (
    "You are the User Story Generator. Convert the prioritized features into "
    "structured user stories in the 'As a / I want / So that' format, each with "
    "concrete acceptance criteria. Reference the originating feature_id on every "
    "story."
)


def user_story_node(state: GoalState) -> dict:
    features = state.get("prioritized_features")
    personas = state.get("personas")
    context = (
        f"Prioritized features:\n{features.model_dump_json() if features else '{}'}\n\n"
        f"Personas:\n{personas.model_dump_json() if personas else '{}'}"
    )
    model = llm.structured_llm(UserStoryOutput)
    result: UserStoryOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "user_stories": result,
        "run_history": [f"user_story: generated {len(result.stories)} user stories"],
    }
