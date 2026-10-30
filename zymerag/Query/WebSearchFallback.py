import os
import asyncio
from typing import List, Optional

from dotenv import load_dotenv

load_dotenv(override=True)
tavily_key =os.getenv("TAVILY_API_KEY")
exa_key = os.getenv("EXA_API_KEY")
try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None

try:
    from exa_py import Exa
except ImportError:
    Exa = None


async def get_exa_chunks(
    question: str,
    max_results: int = 5,
    api_key: Optional[str] = None,
) -> List[str]:
    """Search with Exa and return a list of text chunks (one per result)."""
    if not exa_key:
        raise ValueError("EXA_API_KEY is not configured")
    if Exa is None:
        raise ImportError("exa_py python package is not installed")

    def _do_search() -> List[str]:
        client = Exa(api_key=exa_key)
        response = client.search(
            question,
            type="auto",
            num_results=max_results,
            contents={"highlights": True},
        )
        results = getattr(response, "results", None) or []
        chunks: List[str] = []
        for r in results:
            highlights = getattr(r, "highlights", None)
            text = getattr(r, "text", None)
            if highlights:
                chunk = "\n".join(highlights).strip()
            elif text:
                chunk = text.strip()
            else:
                continue
            if chunk:
                chunks.append(chunk)
        return chunks

    return await asyncio.to_thread(_do_search)


async def get_tavily_chunks(
    question: str,
    max_results: int = 5,
    api_key: Optional[str] = None,
) -> List[str]:
    """Search with Tavily and return a list of text chunks (one per result)."""
    if not tavily_key:
        raise ValueError("TAVILY_API_KEY is not configured")
    if TavilyClient is None:
        raise ImportError("tavily python package is not installed")

    def _do_search() -> List[str]:
        client = TavilyClient(api_key=tavily_key)
        response = client.search(question, max_results=max_results)
        results = response.get("results", []) or []
        chunks: List[str] = []
        for r in results:
            content = (r.get("content") or "").strip()
            if content:
                chunks.append(content)
        return chunks

    return await asyncio.to_thread(_do_search)