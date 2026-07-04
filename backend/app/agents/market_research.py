from app.agents import llm
from app.schemas.models import GoalState, MarketResearchOutput

SYSTEM_PROMPT = (
    "You are the Market Research Agent. You are given the product idea plus live "
    "web search results about competitors and market signals. Synthesize them into "
    "a structured competitor list, market trends, and opportunities. Only cite "
    "sources that actually appeared in the search results provided."
)


def _search_query(state: GoalState) -> str:
    idea = state["idea"]
    return f"competitors and market landscape for: {idea}"


def market_research_node(state: GoalState) -> dict:
    tavily = llm.get_tavily_tool()
    query = _search_query(state)
    search_results = tavily.invoke({"query": query})

    context = f"Idea: {state['idea']}\n\nTavily search results for '{query}':\n{search_results}"
    model = llm.structured_llm(MarketResearchOutput)
    result: MarketResearchOutput = model.invoke([("system", SYSTEM_PROMPT), ("human", context)])
    return {
        "market_research": result,
        "run_history": [f"market_research: found {len(result.competitors)} competitors via Tavily"],
    }
