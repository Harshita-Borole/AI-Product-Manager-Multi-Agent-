import operator
from typing import Annotated, List, Literal, Optional, TypedDict

from pydantic import BaseModel, Field


class GoalPlan(BaseModel):
    restated_idea: str = Field(description="A clear, one-paragraph restatement of the product idea")
    success_criteria: List[str] = Field(description="3-6 measurable criteria that define a successful PRD run")
    open_questions: List[str] = Field(default_factory=list, description="Ambiguities worth flagging early")


class Requirement(BaseModel):
    id: str = Field(description="Short stable id, e.g. FR-1, NFR-1")
    type: Literal["functional", "non_functional"]
    description: str
    rationale: Optional[str] = None


class RequirementAnalysisOutput(BaseModel):
    requirements: List[Requirement]
    assumptions: List[str] = Field(default_factory=list)


class RequirementValidatorOutput(BaseModel):
    draft_requirements: List[Requirement]
    ambiguities: List[str] = Field(default_factory=list)
    conflicts: List[str] = Field(default_factory=list)
    missing_areas: List[str] = Field(default_factory=list)


class ValidatedRequirements(BaseModel):
    requirements: List[Requirement]
    resolution_notes: List[str] = Field(
        default_factory=list, description="How overlaps/conflicts between Analysis and Validator were reconciled"
    )
    open_ambiguities: List[str] = Field(default_factory=list)


class Competitor(BaseModel):
    name: str
    description: str
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)


class MarketResearchOutput(BaseModel):
    competitors: List[Competitor]
    market_trends: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)
    sources: List[str] = Field(default_factory=list, description="URLs pulled from Tavily search results")


class Persona(BaseModel):
    name: str
    role: str
    goals: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    demographics: Optional[str] = None


class PersonaOutput(BaseModel):
    personas: List[Persona]


class PrioritizedFeature(BaseModel):
    id: str = Field(description="Short stable id, e.g. FEAT-1")
    name: str
    description: str
    reach: int = Field(ge=1, le=10, description="RICE reach score 1-10")
    impact: int = Field(ge=1, le=10, description="RICE impact score 1-10")
    confidence: int = Field(ge=1, le=10, description="RICE confidence score 1-10")
    effort: int = Field(ge=1, le=10, description="RICE effort score 1-10 (higher = more effort)")
    rice_score: float = Field(description="(reach * impact * confidence) / effort")
    justification: str


class FeaturePrioritizationOutput(BaseModel):
    features: List[PrioritizedFeature]
    methodology_note: str = Field(
        default="Prioritized using RICE (Reach x Impact x Confidence / Effort) for a numeric, defensible ranking."
    )


class UserStory(BaseModel):
    id: str = Field(description="e.g. US-1")
    feature_id: str = Field(description="References PrioritizedFeature.id")
    as_a: str
    i_want: str
    so_that: str
    acceptance_criteria: List[str]


class UserStoryOutput(BaseModel):
    stories: List[UserStory]


class Sprint(BaseModel):
    sprint_number: int
    goal: str
    story_ids: List[str]
    estimated_effort_points: int


class SprintPlanOutput(BaseModel):
    sprints: List[Sprint]


class Risk(BaseModel):
    id: str = Field(description="e.g. RISK-1")
    category: Literal["technical", "market", "timeline"]
    description: str
    severity: Literal["low", "medium", "high"]
    related_ref: Optional[str] = Field(default=None, description="Feature id or sprint number this risk relates to")
    mitigation: str


class RiskAnalysisOutput(BaseModel):
    risks: List[Risk]


class RoadmapPhase(BaseModel):
    phase_name: str
    timeframe: str = Field(description="e.g. 'Weeks 1-4' or 'Q1'")
    feature_ids: List[str]
    milestones: List[str] = Field(default_factory=list)


class RoadmapOutput(BaseModel):
    phases: List[RoadmapPhase]


class PRDNarrative(BaseModel):
    title: str
    executive_summary: str
    problem_statement: str
    goals: List[str]
    non_goals: List[str] = Field(default_factory=list)


class FeedbackClassification(BaseModel):
    category: Literal["requirements", "features", "roadmap", "other"]
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)


class ApprovalDecision(TypedDict, total=False):
    decision: Literal["approved", "rejected"]
    feedback: Optional[str]


class ClarifyDecision(TypedDict, total=False):
    category: Literal["requirements", "features", "roadmap"]


class GoalState(TypedDict, total=False):
    run_id: str
    idea: str

    plan: Optional[GoalPlan]

    requirements: Optional[RequirementAnalysisOutput]
    validator_findings: Optional[RequirementValidatorOutput]
    validated_requirements: Optional[ValidatedRequirements]

    market_research: Optional[MarketResearchOutput]
    personas: Optional[PersonaOutput]

    prioritized_features: Optional[FeaturePrioritizationOutput]
    user_stories: Optional[UserStoryOutput]
    sprint_plan: Optional[SprintPlanOutput]
    risks: Optional[RiskAnalysisOutput]
    roadmap: Optional[RoadmapOutput]
    prd_document: Optional[str]

    approval_status: Optional[Literal["pending", "approved", "rejected"]]
    feedback: Optional[str]
    feedback_classification: Optional[FeedbackClassification]
    revision_targets: Optional[List[str]]
    revision_count: int

    run_history: Annotated[List[str], operator.add]
