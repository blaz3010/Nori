from zymerag.Backend.Controller.query_controller import query_endpoint
import sys
import os

from zymerag.LLM.Llm import generate_answer
from typing import List, Tuple

from zymerag.Query.WebSearchFallback import get_exa_chunks, get_tavily_chunks
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dotenv import load_dotenv
load_dotenv(override=True)
from graphlit import Graphlit
import asyncio
from dbhelper.db_helper import (
    get_content_ids, get_feed_ids,get_channel_knowledge_sources
)

SMALL_TALK = {"hi", "hello", "hey", "thanks", "thank you", "bye", "goodbye", "ok", "okay"}

def is_small_talk(question: str) -> bool:
    return question.strip().lower() in SMALL_TALK

def build_or_filter(content_ids: list, feed_ids: list) -> list | None:
    ans=[]
    for id in content_ids:
        ans.append(id)
    for id in feed_ids:
        ans.append(id)
    return ans


async def query_graphlit(
    server_id: str,
    channel_id: str,
    question: str,
    language: str = "english",
    tone: str = "professional",
    prv_messages: str = "",
) -> str:
    print(f"Query Graphlit Called WITH Language: {language}, Tone: {tone}")
    if is_small_talk(question):
        return "Hello! How can I help you today?",[]
    try:
        result=await get_channel_knowledge_sources(server_id,channel_id)
        if result:
            content_ids = [row["content_id"] for row in result if row.get("content_id")]
            feed_ids    = [row["feed_id"] for row in result if row.get("feed_id")]
        else:
            content_ids = await get_content_ids(server_id)
            feed_ids    = await get_feed_ids(server_id)
    except Exception as e:
        print(f"[WARN] DB fetch content/feed ids failed: {e}")
        content_ids, feed_ids = [], []

    if not content_ids and not feed_ids:
        return "No knowledge base found for this server.",[]
    try:
        or_filter = build_or_filter(content_ids, feed_ids)
        result=await query_endpoint(question,ids=or_filter)
        if result is None :
            return "I don't know",[]
        return result[:1800]
    except Exception as e:
        print(f"[WARN] Failed to delete KB conversation: {e}")

async def query_graphlit_without_language(
    server_id: str,
    channel_id: str,
    question: str,
    prv_messages: str = "",
) -> str:
    print("Query Graphlit Called WITH Language: english, Tone: professional")
    if is_small_talk(question):
        return "Hello! How can I help you today?", []
    try:
        result = await get_channel_knowledge_sources(server_id, channel_id)
        if result:
            content_ids = [row["content_id"] for row in result if row.get("content_id")]
            feed_ids = [row["feed_id"] for row in result if row.get("feed_id")]
        else:
            content_ids = await get_content_ids(server_id)
            feed_ids = await get_feed_ids(server_id)
    except Exception as e:
        print(f"[WARN] DB fetch content/feed ids failed: {e}")
        content_ids, feed_ids = [], []
    if not content_ids and not feed_ids:
        return "No knowledge base found for this server.", []
    try:
        or_filter = build_or_filter(content_ids, feed_ids)
        result = await query_endpoint(question, ids=or_filter)
        if result is None:
            return "I don't know", []
        return result[:1800]
    except Exception as e:
        print(f"[WARN] Failed to query knowledge base: {e}")
        return "I don't know", []


async def query_graphlit_web(
    server_id: str,
    question: str,
    language: str = "english",
    tone: str = "professional",
    prv_messages: str = "",
) ->str:
    print("Query Web Called")

    if is_small_talk(question):
        return "Hello! How can I help you today?", []

    # 1. Try Exa first, then fall back to Tavily if no chunks come back
    chunks: List[str] = []
    for name, search_fn in (("Exa", get_exa_chunks), ("Tavily", get_tavily_chunks)):
        try:
            chunks = await search_fn(question)
            if chunks:
                break
            print(f"[WARN] {name} returned no chunks, trying fallback")
        except Exception as exc:
            print(f"[WARN] {name} failed: {exc}")

    if not chunks:
        return "I could not find sufficient information from web search for this query.", []

    # 2. Build the context and generate the answer
    context = "\n\n---\n\n".join(chunks)[:6000]

    try:
        answer = await generate_answer(question, context)
    except Exception as exc:
        print(f"[ERROR] query_graphlit_web: {exc}")
        return "Sorry, web search is temporarily unavailable. Please try again.", []

    if not answer:
        return "I don't know", []

    return answer[:1800], []
        

 
 