from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import Config


@lru_cache(maxsize=1)
def get_llm(temperature: float = 0.3) -> ChatGoogleGenerativeAI:
    if not Config.GOOGLE_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY is not set in the environment (.env)")
    if not Config.GEMINI_MODEL:
        raise RuntimeError("GEMINI_MODEL is not set in the environment (.env)")
    return ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=temperature,
    )


def structured_llm(schema, temperature: float = 0.3):
    return get_llm(temperature=temperature).with_structured_output(schema)


@lru_cache(maxsize=1)
def get_tavily_tool():
    from langchain_tavily import TavilySearch

    if not Config.TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is not set in the environment (.env)")
    return TavilySearch(max_results=5, tavily_api_key=Config.TAVILY_API_KEY)
