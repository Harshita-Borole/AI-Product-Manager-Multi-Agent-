from langgraph.graph import END

from app.schemas.models import GoalState

REVISION_ENTRY_NODE = {
    "requirements": ["requirement_analysis", "requirement_validator"],
    "features": "feature_prioritization",
    "roadmap": "roadmap",
}


def route_after_approval(state: GoalState) -> str:
    if state.get("approval_status") == "approved":
        return END
    return "feedback_analyzer"


def route_after_feedback(state: GoalState) -> str:
    targets = state.get("revision_targets")
    if not targets:
        return "clarify_feedback"
    return REVISION_ENTRY_NODE.get(targets[0], "clarify_feedback")


def route_after_clarify(state: GoalState) -> str:
    targets = state.get("revision_targets") or ["requirements"]
    return REVISION_ENTRY_NODE.get(targets[0], "requirement_analysis")
