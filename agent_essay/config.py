"""write config helper"""
from dataclasses import dataclass
import os
from typing import Optional, Protocol
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()
try:
    from langchain_openai import ChatOpenAI
except ImportError as exc:
    raise RuntimeError(
        "langchain-openai must be installed. "
        "Add it to requirements.txt and reinstall the dependencies."
    ) from exc
try:
    from langchain_tavily import TavilySearch
except ImportError:
    TavilySearch = None  # type: ignore[assignment]



class SearchTool(Protocol):
    def invoke(self, input: dict) -> list|dict:
        ...

@dataclass
class Settings:
    model: str = os.environ.get("MODEL_NAME", "gpt-4o-mini")
    temperature: float = float(os.environ.get("ESSAY_AGENT_TEMPERATURE", 0.2))
    tavily_depth: str = os.environ.get("TAVILY_DEPTH", "advanced")



def get_search_tool() -> Optional[SearchTool]:
    if TavilySearch is None:
        return None
    api_key=os.environ["TAVILY_API_KEY"]
    if not api_key:
        return None
    settings = Settings()
    return TavilySearch(tavily_api_key=api_key)

def get_llm()-> ChatOpenAI:
    settings=Settings()
    return ChatOpenAI(model=settings.model, temperature=settings.temperature)