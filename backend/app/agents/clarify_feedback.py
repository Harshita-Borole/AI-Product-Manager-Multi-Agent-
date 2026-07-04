from langgraph.types import interrupt

from app.schemas.models import GoalState


def clarify_feedback_node(state: GoalState) -> dict:
    classification = state.get("feedback_classification")
    pick = interrupt(
        {
            "type": "clarify_request",
            "feedback": state.get("feedback"),
            "analyzer_reasoning": classification.reasoning if classification else None,
            "message": "Feedback couldn't be confidently classified. Which stage does it affect?",
            "options": ["requirements", "features", "roadmap"],
        }
    )
    category = pick.get("category", "requirements")
    return {
        "revision_targets": [category],
        "run_history": [f"clarify_feedback: human selected '{category}'"],
    }
