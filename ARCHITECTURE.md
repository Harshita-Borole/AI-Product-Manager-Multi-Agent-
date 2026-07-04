# Architecture

This document covers the four things worth being able to explain clearly in an interview:
state schema, parallel fan-out/fan-in, the HITL interrupt mechanism, and conditional
revision routing. Code references point at `backend/app/...`.

## 1. State schema

`GoalState` (`app/schemas/models.py`) is a single `TypedDict` shared across every node in
the graph. Every agent reads whatever subset of it they need and returns a **partial**
dict of the keys they own -- LangGraph merges that partial update into the shared state
before the next superstep runs.

```python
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
```

Every field that holds an agent's output is typed as a **Pydantic model**, not a string --
every LLM call in the system is bound via `.with_structured_output(SomeModel)`
(`app/agents/llm.py::structured_llm`), so there is no regex-parsing of free text anywhere
in the pipeline. `run_history` is the one field two nodes can write in the *same*
superstep (a fan-out pair both log a line), so it's annotated with `operator.add` --
without a reducer, two concurrent writers to the same key raise
`InvalidUpdateError`; with one, LangGraph concatenates instead of conflicting.

## 2. Parallel fan-out / fan-in

There are two real parallel branches, not sequential calls dressed up as parallel:

```
goal_manager ──▶ requirement_analysis ──┐
             └─▶ requirement_validator ─┴─▶ merge_requirements
merge_requirements ──▶ market_research ──┐
                    └─▶ persona ─────────┴─▶ feature_prioritization
```

Both pairs are wired with two separate `add_edge` calls into the same downstream node
(`app/graph/builder.py`). LangGraph's execution model is Pregel-style supersteps: a node
runs once triggered by *any* incoming edge, but if two predecessors both write in the
same superstep (because they were fanned out from the same common ancestor a moment
earlier), the join node sees both updates and executes exactly once, not twice. That's
what makes `merge_requirements` and `feature_prioritization` behave as true fan-in points
without any manual synchronization code.

The subtle design point: **Requirement Analysis and Requirement Validator do not see each
other's output.** A validator that reviews the analysis agent's output isn't actually
parallel -- it has a data dependency. So `requirement_validator` independently re-derives
its own draft requirements straight from the raw idea, flags ambiguities/conflicts/gaps,
and `merge_requirements` (an LLM call in its own right) reconciles both independent drafts
into `validated_requirements`. This keeps the fan-out real while still getting a
meaningful cross-check.

## 3. HITL interrupt mechanism

`human_approval` and `clarify_feedback` (`app/agents/human_approval.py`,
`app/agents/clarify_feedback.py`) call LangGraph's `interrupt()` function:

```python
decision = interrupt({
    "type": "approval_request",
    "prd_document": state.get("prd_document"),
    "message": "Approve or reject this PRD. If rejecting, include feedback.",
})
```

Mechanically, `interrupt()` raises a `GraphInterrupt` internally to unwind the call stack
-- it does not return a value on the pausing call. The compiled graph catches that,
persists the current state via its **checkpointer** keyed on `thread_id` (the run's UUID,
`app/graph/checkpointer.py`), and `graph.invoke(...)` returns a dict containing
`"__interrupt__"` instead of raising up to the caller. Flask (`app/graph/runner.py`)
detects that key, stores the interrupt payload, and returns.

To resume, a *later, independent* HTTP request calls:

```python
graph.invoke(Command(resume={"decision": "approved"}), config={"configurable": {"thread_id": run_id}})
```

`Command(resume=...)` re-enters the graph at the exact checkpoint, and the value passed
becomes the return value of the `interrupt()` call inside the node -- execution continues
from there as if it had never paused. This is what makes the HITL gate survive across
separate Flask requests (and, with the SQLite checkpointer, across a server restart):
the graph's state lives in the checkpoint, not in Python call-stack/thread memory.

One easy-to-miss gotcha instrumented against in `app/graph/instrumentation.py`: since
`interrupt()` works by raising, a naive `try/except Exception` wrapper around a node call
(e.g. to publish progress events) will catch `GraphInterrupt` too and misreport a pause as
a node failure. The fix is to catch `GraphInterrupt` first and re-raise it untouched.

## 4. Conditional revision routing

This is the most important demonstration point: **rejecting a PRD does not restart the
whole graph.** `feedback_analyzer` classifies the human's free-text feedback into exactly
one of `requirements | features | roadmap | other` (an LLM call bound to
`FeedbackClassification`), and `add_conditional_edges` (`app/graph/router.py`,
`app/graph/builder.py`) routes based on that classification:

```python
REVISION_ENTRY_NODE = {
    "requirements": ["requirement_analysis", "requirement_validator"],
    "features": "feature_prioritization",
    "roadmap": "roadmap",
}
```

- **`requirements`** re-enters at *both* `requirement_analysis` and
  `requirement_validator` together (the routing function returns a list, which LangGraph
  fans out to both nodes in parallel). This has to be the pair, not just one of them --
  re-entering at only `requirement_analysis` would let `merge_requirements` fire off a
  stale sibling that never re-ran this leg. Re-entering at both recreates the exact same
  fan-out/fan-in shape as the original run.
- **`features`** and **`roadmap`** re-enter at a single node. Each is itself a join point
  (or fully downstream of one), so it just reads its unaffected upstream state --
  `market_research`, `personas`, etc. -- straight from the checkpoint, untouched.
- **`other`**: rather than guessing, `clarify_feedback` interrupts *again* and asks the
  human to explicitly pick one of the three categories, then routes the same way.

Every path re-joins the same static downstream edges the happy path uses (e.g. `roadmap
-> documentation -> human_approval`), so "re-run only the affected agent(s)" and "re-run
everything downstream of them" both fall out of the normal graph edges -- there's no
separate manual re-run code path to keep in sync with the main one.

```
feedback_analyzer ──requirements──▶ [requirement_analysis ‖ requirement_validator] ──▶ merge_requirements ──▶ ... ──▶ human_approval
                  ──features─────▶ feature_prioritization ──▶ user_story ──▶ ... ──▶ human_approval
                  ──roadmap──────▶ roadmap ──▶ documentation ──▶ human_approval
                  ──other────────▶ clarify_feedback ──▶ (same three targets, human-picked)
```

This was verified in two ways: `backend/tests/test_graph_mock.py` asserts, per category,
exactly which `run_history` entries appear on a second pass (e.g. a `"roadmap"`-only
revision must NOT contain `requirement_analysis`, `market_research`, or
`feature_prioritization`) -- and the same behavior was confirmed end-to-end over real
HTTP + SSE with a stubbed LLM during development.

## Why RICE over MoSCoW for feature prioritization

`feature_prioritization` scores features with RICE (Reach x Impact x Confidence / Effort)
rather than MoSCoW. RICE produces a numeric, auto-sortable ranking, which matters
specifically because of the revision loop: if requirements change and features get
re-prioritized, the system can just re-sort by `rice_score` and show a diff, whereas
MoSCoW's four coarse buckets (Must/Should/Could/Won't) don't give a stable ordering
within a bucket and are harder to justify numerically to a stakeholder in a demo.

## Why Gemini model choice is left to you

The model name is read from `GEMINI_MODEL` in `.env` with no hardcoded default in code
(see `app/agents/llm.py`) -- this is deliberate so you can trade off cost vs. quality
yourself (e.g. a fast/cheap Flash-tier model for quick iteration while building, a
Pro-tier model for a polished demo) without touching code.
