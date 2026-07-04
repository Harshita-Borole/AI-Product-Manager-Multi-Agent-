from app.agents import llm
from app.schemas.models import GoalState, ValidatedRequirements

SYSTEM_PROMPT = (
    "You are reconciling two independently produced requirement drafts for the "
    "same product idea: one from a Requirement Analysis agent, one from a "
    "Requirement Validator agent. Merge them into a single de-duplicated "
    "requirement list, re-numbering ids consistently (FR-1, FR-2, ... / NFR-1, "
    "NFR-2, ...). Note in resolution_notes how you handled any overlaps or "
    "conflicts between the two drafts, and carry forward any ambiguities the "
    "Validator flagged that are still unresolved."
)


def merge_requirements_node(state: GoalState) -> dict:
    analysis = state.get("requirements")
    validator = state.get("validator_findings")
    context = (
        f"Requirement Analysis output:\n{analysis.model_dump_json(indent=2) if analysis else '{}'}\n\n"
        f"Requirement Validator output:\n{validator.model_dump_json(indent=2) if validator else '{}'}"
    )
    model = llm.structured_llm(ValidatedRequirements)
    result: ValidatedRequirements = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "validated_requirements": result,
        "run_history": [f"merge_requirements: reconciled into {len(result.requirements)} validated requirements"],
    }
