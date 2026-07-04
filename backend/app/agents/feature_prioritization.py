from app.agents import llm
from app.schemas.models import FeaturePrioritizationOutput, GoalState

SYSTEM_PROMPT = (
    "You are the Feature Prioritization Agent. Using the validated requirements, "
    "market research, and personas, propose a feature list and score each one with "
    "RICE (Reach, Impact, Confidence, Effort -- each 1-10) and compute "
    "rice_score = (reach * impact * confidence) / effort. RICE is used here "
    "because it produces a defensible numeric ranking (rather than MoSCoW's "
    "coarser buckets), which is easier to justify to stakeholders and to re-sort "
    "automatically when requirements change during the revision loop. Order the "
    "returned features by descending rice_score."
)


def feature_prioritization_node(state: GoalState) -> dict:
    validated = state.get("validated_requirements")
    market = state.get("market_research")
    personas = state.get("personas")
    context = (
        f"Validated requirements:\n{validated.model_dump_json() if validated else '{}'}\n\n"
        f"Market research:\n{market.model_dump_json() if market else '{}'}\n\n"
        f"Personas:\n{personas.model_dump_json() if personas else '{}'}"
    )
    model = llm.structured_llm(FeaturePrioritizationOutput)
    result: FeaturePrioritizationOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "prioritized_features": result,
        "run_history": [f"feature_prioritization: ranked {len(result.features)} features via RICE"],
    }
