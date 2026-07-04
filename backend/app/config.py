import os
from dotenv import load_dotenv

load_dotenv()


def _bool_env(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


class Config:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "ai-product-manager")

    NO_DB = _bool_env("NO_DB", False)
    SQLITE_PATH = os.getenv("SQLITE_PATH", "./data/app.db")
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))

    @classmethod
    def apply_langsmith_env(cls):
        if cls.LANGCHAIN_API_KEY:
            os.environ.setdefault("LANGCHAIN_TRACING_V2", cls.LANGCHAIN_TRACING_V2)
            os.environ.setdefault("LANGCHAIN_API_KEY", cls.LANGCHAIN_API_KEY)
            os.environ.setdefault("LANGCHAIN_PROJECT", cls.LANGCHAIN_PROJECT)
        else:
            os.environ["LANGCHAIN_TRACING_V2"] = "false"


Config.apply_langsmith_env()
