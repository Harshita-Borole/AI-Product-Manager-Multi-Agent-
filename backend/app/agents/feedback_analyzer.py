from app.agents import llm
from app.schemas.models import FeedbackClassification, GoalState

SYSTEM_PROMPT = (
    "You are the Feedback Analyzer. A human rejected a generated PRD and gave "
    "free-text feedback. Classify which single stage it primarily affects: "
    "'requirements' (the underlying requirements are wrong/incomplete), "
    "'features' (prioritization/feature set is wrong -- requirements are fine), "
    "'roadmap' (only sequencing/timeline is wrong -- features and requirements "
    "are fine), or 'other' if you cannot confidently tell which of those three it "
    "is. Only use 'other' when genuinely ambiguous, since it costs an extra human "
    "round-trip to clarify."
)


def feedback_analyzer_node(state: GoalState) -> dict:
    feedback = state.get("feedback") or ""
    model = llm.structured_llm(FeedbackClassification)
    classification: FeedbackClassification = model.invoke([("system", SYSTEM_PROMPT), ("human", feedback)])

    revision_targets = None
    if classification.category != "other":
        revision_targets = [classification.category]

    return {
        "feedback_classification": classification,
        "revision_targets": revision_targets,
        "revision_count": state.get("revision_count", 0) + 1,
        "run_history": [f"feedback_analyzer: classified feedback as '{classification.category}'"],
    }
