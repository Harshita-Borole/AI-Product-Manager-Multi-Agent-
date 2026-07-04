from app.agents import llm
from app.schemas.models import GoalState, RequirementValidatorOutput

SYSTEM_PROMPT = (
    "You are the Requirement Validator. Independently draft your own view of the "
    "functional and non-functional requirements implied by the product idea below "
    "-- do not assume any other analysis has happened yet. Then flag ambiguities, "
    "internal conflicts, and areas the idea leaves completely unaddressed. This "
    "runs in parallel with a separate Requirement Analysis agent; your draft will "
    "be cross-checked against theirs afterwards, so focus on independent judgment "
    "rather than trying to guess what another agent produced."
)


def requirement_validator_node(state: GoalState) -> dict:
    idea = state["idea"]
    plan = state.get("plan")
    context = f"Idea: {idea}\nSuccess criteria: {plan.success_criteria if plan else []}"
    model = llm.structured_llm(RequirementValidatorOutput)
    result: RequirementValidatorOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "validator_findings": result,
        "run_history": [
            f"requirement_validator: drafted {len(result.draft_requirements)} requirements independently, "
            f"flagged {len(result.ambiguities) + len(result.conflicts)} issues"
        ],
    }
