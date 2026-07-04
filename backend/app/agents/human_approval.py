from langgraph.types import interrupt

from app.schemas.models import GoalState


def human_approval_node(state: GoalState) -> dict:
    decision = interrupt(
        {
            "type": "approval_request",
            "prd_document": state.get("prd_document"),
            "message": "Approve or reject this PRD. If rejecting, include feedback.",
        }
    )
    approval_status = decision.get("decision", "rejected")
    feedback = decision.get("feedback")
    return {
        "approval_status": approval_status,
        "feedback": feedback,
        "run_history": [f"human_approval: decision={approval_status}"],
    }
