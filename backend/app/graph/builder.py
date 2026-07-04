from langgraph.graph import END, StateGraph

from app.agents.clarify_feedback import clarify_feedback_node
from app.agents.documentation import documentation_node
from app.agents.feature_prioritization import feature_prioritization_node
from app.agents.feedback_analyzer import feedback_analyzer_node
from app.agents.goal_manager import goal_manager_node
from app.agents.human_approval import human_approval_node
from app.agents.market_research import market_research_node
from app.agents.persona import persona_node
from app.agents.requirement_analysis import requirement_analysis_node
from app.agents.requirement_merge import merge_requirements_node
from app.agents.requirement_validator import requirement_validator_node
from app.agents.risk_analysis import risk_analysis_node
from app.agents.roadmap import roadmap_node
from app.agents.sprint_planning import sprint_planning_node
from app.agents.user_story import user_story_node
from app.graph.instrumentation import with_progress
from app.graph.router import route_after_approval, route_after_clarify, route_after_feedback
from app.schemas.models import GoalState


def build_graph(checkpointer=None):
    graph = StateGraph(GoalState)

    graph.add_node("goal_manager", with_progress("goal_manager")(goal_manager_node))
    graph.add_node("requirement_analysis", with_progress("requirement_analysis")(requirement_analysis_node))
    graph.add_node("requirement_validator", with_progress("requirement_validator")(requirement_validator_node))
    graph.add_node("merge_requirements", with_progress("merge_requirements")(merge_requirements_node))
    graph.add_node("market_research", with_progress("market_research")(market_research_node))
    graph.add_node("persona", with_progress("persona")(persona_node))
    graph.add_node("feature_prioritization", with_progress("feature_prioritization")(feature_prioritization_node))
    graph.add_node("user_story", with_progress("user_story")(user_story_node))
    graph.add_node("sprint_planning", with_progress("sprint_planning")(sprint_planning_node))
    graph.add_node("risk_analysis", with_progress("risk_analysis")(risk_analysis_node))
    graph.add_node("roadmap", with_progress("roadmap")(roadmap_node))
    graph.add_node("documentation", with_progress("documentation")(documentation_node))
    graph.add_node("human_approval", with_progress("human_approval")(human_approval_node))
    graph.add_node("feedback_analyzer", with_progress("feedback_analyzer")(feedback_analyzer_node))
    graph.add_node("clarify_feedback", with_progress("clarify_feedback")(clarify_feedback_node))

    graph.set_entry_point("goal_manager")

    graph.add_edge("goal_manager", "requirement_analysis")
    graph.add_edge("goal_manager", "requirement_validator")
    graph.add_edge("requirement_analysis", "merge_requirements")
    graph.add_edge("requirement_validator", "merge_requirements")

    graph.add_edge("merge_requirements", "market_research")
    graph.add_edge("merge_requirements", "persona")
    graph.add_edge("market_research", "feature_prioritization")
    graph.add_edge("persona", "feature_prioritization")

    graph.add_edge("feature_prioritization", "user_story")
    graph.add_edge("user_story", "sprint_planning")
    graph.add_edge("sprint_planning", "risk_analysis")
    graph.add_edge("risk_analysis", "roadmap")
    graph.add_edge("roadmap", "documentation")
    graph.add_edge("documentation", "human_approval")

    graph.add_conditional_edges(
        "human_approval",
        route_after_approval,
        [END, "feedback_analyzer"],
    )

    graph.add_conditional_edges(
        "feedback_analyzer",
        route_after_feedback,
        ["requirement_analysis", "requirement_validator", "feature_prioritization", "roadmap", "clarify_feedback"],
    )
    graph.add_conditional_edges(
        "clarify_feedback",
        route_after_clarify,
        ["requirement_analysis", "requirement_validator", "feature_prioritization", "roadmap"],
    )

    return graph.compile(checkpointer=checkpointer)
