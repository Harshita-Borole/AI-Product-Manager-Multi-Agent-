from app.agents import llm
from app.schemas.models import GoalState, PersonaOutput

SYSTEM_PROMPT = (
    "You are the Persona Agent. Based on the product idea and validated "
    "requirements, generate 2-4 realistic target user personas, each with a role, "
    "goals, pain points, and brief demographics."
)


def persona_node(state: GoalState) -> dict:
    idea = state["idea"]
    validated = state.get("validated_requirements")
    context = f"Idea: {idea}\nValidated requirements: {validated.model_dump_json() if validated else '{}'}"
    model = llm.structured_llm(PersonaOutput)
    result: PersonaOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "personas": result,
        "run_history": [f"persona: generated {len(result.personas)} personas"],
    }
