from app.agents import llm
from app.schemas.models import GoalState, PRDNarrative

SYSTEM_PROMPT = (
    "You are the Documentation Agent. Write the prose front-matter for a PRD: a "
    "title, an executive summary, a problem statement, goals, and non-goals. Base "
    "this strictly on the idea and validated requirements provided -- the rest of "
    "the document (features, stories, sprints, risks, roadmap) is assembled "
    "separately from structured state, so do not repeat those in full here."
)


def _render_markdown(state: GoalState, narrative: PRDNarrative) -> str:
    validated = state.get("validated_requirements")
    market = state.get("market_research")
    personas = state.get("personas")
    features = state.get("prioritized_features")
    stories = state.get("user_stories")
    sprints = state.get("sprint_plan")
    risks = state.get("risks")
    roadmap = state.get("roadmap")

    lines = [f"# {narrative.title}", "", "## Executive Summary", narrative.executive_summary, ""]
    lines += ["## Problem Statement", narrative.problem_statement, ""]
    lines += ["## Goals", *[f"- {g}" for g in narrative.goals], ""]
    if narrative.non_goals:
        lines += ["## Non-Goals", *[f"- {g}" for g in narrative.non_goals], ""]

    lines += ["## Requirements"]
    if validated:
        for r in validated.requirements:
            lines.append(f"- **{r.id}** ({r.type}): {r.description}")
    lines.append("")

    lines += ["## Market Research"]
    if market:
        lines.append("### Competitors")
        for c in market.competitors:
            lines.append(f"- **{c.name}**: {c.description}")
            if c.strengths:
                lines.append(f"  - Strengths: {', '.join(c.strengths)}")
            if c.weaknesses:
                lines.append(f"  - Weaknesses: {', '.join(c.weaknesses)}")
        if market.market_trends:
            lines += ["", "### Market Trends", *[f"- {t}" for t in market.market_trends]]
        if market.opportunities:
            lines += ["", "### Opportunities", *[f"- {o}" for o in market.opportunities]]
        if market.sources:
            lines += ["", "### Sources", *[f"- {s}" for s in market.sources]]
    lines.append("")

    lines += ["## Personas"]
    if personas:
        for p in personas.personas:
            lines.append(f"- **{p.name}** ({p.role})")
            if p.goals:
                lines.append(f"  - Goals: {', '.join(p.goals)}")
            if p.pain_points:
                lines.append(f"  - Pain points: {', '.join(p.pain_points)}")
            if p.demographics:
                lines.append(f"  - Demographics: {p.demographics}")
    lines.append("")

    lines += ["## Prioritized Features (RICE)"]
    if features:
        lines.append("| ID | Name | RICE Score | Justification |")
        lines.append("|---|---|---|---|")
        for f in features.features:
            lines.append(f"| {f.id} | {f.name} | {f.rice_score:.1f} | {f.justification} |")
    lines.append("")

    lines += ["## User Stories"]
    if stories:
        for s in stories.stories:
            lines.append(f"- **{s.id}** ({s.feature_id}): As a {s.as_a}, I want {s.i_want}, so that {s.so_that}")
    lines.append("")

    lines += ["## Sprint Plan"]
    if sprints:
        for sp in sprints.sprints:
            lines.append(f"- **Sprint {sp.sprint_number}** ({sp.estimated_effort_points} pts): {sp.goal}")
    lines.append("")

    lines += ["## Risks"]
    if risks:
        for rk in risks.risks:
            lines.append(f"- **{rk.id}** [{rk.category}/{rk.severity}]: {rk.description} -- _Mitigation_: {rk.mitigation}")
    lines.append("")

    lines += ["## Roadmap"]
    if roadmap:
        for phase in roadmap.phases:
            lines.append(f"- **{phase.phase_name}** ({phase.timeframe}): features {', '.join(phase.feature_ids)}")

    return "\n".join(lines)


def documentation_node(state: GoalState) -> dict:
    idea = state["idea"]
    validated = state.get("validated_requirements")
    context = f"Idea: {idea}\nValidated requirements: {validated.model_dump_json() if validated else '{}'}"
    model = llm.structured_llm(PRDNarrative)
    narrative: PRDNarrative = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    markdown = _render_markdown(state, narrative)
    return {
        "prd_document": markdown,
        "run_history": ["documentation: compiled final PRD markdown"],
    }
