import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from app.schemas.models import (
    FeaturePrioritizationOutput,
    FeedbackClassification,
    GoalPlan,
    MarketResearchOutput,
    PersonaOutput,
    PRDNarrative,
    PrioritizedFeature,
    Requirement,
    RequirementAnalysisOutput,
    RequirementValidatorOutput,
    RiskAnalysisOutput,
    RoadmapOutput,
    SprintPlanOutput,
    UserStory,
    UserStoryOutput,
    ValidatedRequirements,
)

FIXTURES = {
    GoalPlan: GoalPlan(restated_idea="A todo app", success_criteria=["ships an MVP"], open_questions=[]),
    RequirementAnalysisOutput: RequirementAnalysisOutput(
        requirements=[Requirement(id="FR-1", type="functional", description="Users can add tasks")]
    ),
    RequirementValidatorOutput: RequirementValidatorOutput(
        draft_requirements=[Requirement(id="FR-1", type="functional", description="Users can add tasks")],
        ambiguities=[],
        conflicts=[],
        missing_areas=[],
    ),
    ValidatedRequirements: ValidatedRequirements(
        requirements=[Requirement(id="FR-1", type="functional", description="Users can add tasks")]
    ),
    MarketResearchOutput: MarketResearchOutput(competitors=[], market_trends=[], opportunities=[], sources=[]),
    PersonaOutput: PersonaOutput(personas=[]),
    FeaturePrioritizationOutput: FeaturePrioritizationOutput(
        features=[
            PrioritizedFeature(
                id="FEAT-1",
                name="Add task",
                description="Add a task",
                reach=8,
                impact=8,
                confidence=8,
                effort=2,
                rice_score=25.6,
                justification="Core value",
            )
        ]
    ),
    UserStoryOutput: UserStoryOutput(
        stories=[
            UserStory(
                id="US-1",
                feature_id="FEAT-1",
                as_a="user",
                i_want="to add a task",
                so_that="I can track my work",
                acceptance_criteria=["task appears in list"],
            )
        ]
    ),
    SprintPlanOutput: SprintPlanOutput(sprints=[]),
    RiskAnalysisOutput: RiskAnalysisOutput(risks=[]),
    RoadmapOutput: RoadmapOutput(phases=[]),
    PRDNarrative: PRDNarrative(
        title="Todo App PRD",
        executive_summary="A simple todo app.",
        problem_statement="People forget things.",
        goals=["Let users track tasks"],
    ),
}


class FakeStructuredModel:
    def __init__(self, schema):
        self.schema = schema

    def invoke(self, messages):
        return FIXTURES[self.schema]


def fake_structured_llm(schema, temperature: float = 0.3):
    return FakeStructuredModel(schema)


class FakeTavily:
    def invoke(self, args):
        return [{"title": "Fake competitor", "url": "https://example.com", "content": "..."}]


def fake_get_tavily_tool():
    return FakeTavily()


def make_test_graph(monkeypatch, feedback_category="requirements"):
    from app.agents import llm as llm_module

    monkeypatch.setattr(llm_module, "structured_llm", fake_structured_llm)
    monkeypatch.setattr(llm_module, "get_tavily_tool", fake_get_tavily_tool)

    FIXTURES[FeedbackClassification] = FeedbackClassification(
        category=feedback_category, reasoning="test", confidence=0.9
    )

    from app.graph.builder import build_graph

    return build_graph(checkpointer=MemorySaver())


def test_happy_path_runs_to_approval(monkeypatch):
    graph = make_test_graph(monkeypatch)
    config = {"configurable": {"thread_id": "test-1"}}
    result = graph.invoke({"run_id": "test-1", "idea": "A todo app"}, config=config)

    assert "__interrupt__" in result
    assert result["__interrupt__"][0].value["type"] == "approval_request"

    state = graph.get_state(config).values
    assert state["prd_document"] is not None
    assert state["validated_requirements"].requirements[0].id == "FR-1"
    assert state["prioritized_features"].features[0].id == "FEAT-1"


def test_approval_ends_graph(monkeypatch):
    graph = make_test_graph(monkeypatch)
    config = {"configurable": {"thread_id": "test-2"}}
    graph.invoke({"run_id": "test-2", "idea": "A todo app"}, config=config)

    graph.invoke(Command(resume={"decision": "approved"}), config=config)
    state = graph.get_state(config)
    assert state.next == ()
    assert state.values["approval_status"] == "approved"


def test_rejection_requirements_reruns_fanout_pair(monkeypatch):
    graph = make_test_graph(monkeypatch, feedback_category="requirements")
    config = {"configurable": {"thread_id": "test-3"}}
    graph.invoke({"run_id": "test-3", "idea": "A todo app"}, config=config)

    result = graph.invoke(
        Command(resume={"decision": "rejected", "feedback": "requirements are incomplete"}), config=config
    )

    assert "__interrupt__" in result
    state = graph.get_state(config).values
    assert state["feedback_classification"].category == "requirements"
    assert state["revision_targets"] == ["requirements"]
    assert state["revision_count"] == 1
    assert state["prd_document"] is not None


def test_rejection_roadmap_skips_upstream_agents(monkeypatch):
    graph = make_test_graph(monkeypatch, feedback_category="roadmap")
    config = {"configurable": {"thread_id": "test-4"}}
    graph.invoke({"run_id": "test-4", "idea": "A todo app"}, config=config)

    history_before = graph.get_state(config).values["run_history"]
    graph.invoke(Command(resume={"decision": "rejected", "feedback": "timeline is unrealistic"}), config=config)

    history_after = graph.get_state(config).values["run_history"]
    new_entries = history_after[len(history_before):]
    touched_nodes = {entry.split(":")[0] for entry in new_entries}

    assert "feedback_analyzer" in touched_nodes
    assert "roadmap" in touched_nodes
    assert "documentation" in touched_nodes
    assert "human_approval" in touched_nodes
    assert "requirement_analysis" not in touched_nodes
    assert "market_research" not in touched_nodes
    assert "feature_prioritization" not in touched_nodes


def test_other_feedback_asks_for_clarification(monkeypatch):
    graph = make_test_graph(monkeypatch, feedback_category="other")
    config = {"configurable": {"thread_id": "test-5"}}
    graph.invoke({"run_id": "test-5", "idea": "A todo app"}, config=config)

    result = graph.invoke(Command(resume={"decision": "rejected", "feedback": "this feels off"}), config=config)

    assert "__interrupt__" in result
    assert result["__interrupt__"][0].value["type"] == "clarify_request"

    result2 = graph.invoke(Command(resume={"category": "features"}), config=config)
    assert "__interrupt__" in result2
    state = graph.get_state(config).values
    assert state["revision_targets"] == ["features"]


if __name__ == "__main__":
    import pytest

    sys.exit(pytest.main([__file__, "-v"]))
