import sys
import os
import httpx
from typing import Any

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dotenv import load_dotenv
from utils.zymeragclient import get_zymerag_client
from dbhelper.db_helper import (
    get_content_ids,
    get_feed_ids,
    get_channel_knowledge_sources,
)

load_dotenv()

QUERY_ENDPOINT = "/query/query"
WEB_SEARCH_ENDPOINT = "/query/web_search"

QUERY_TIMEOUT = httpx.Timeout(60.0)

SMALL_TALK = {
    "hi", "hello", "hey", "thanks", "thank you",
    "bye", "goodbye", "ok", "okay"
}


def is_small_talk(question: str) -> bool:
    return question.strip().lower() in SMALL_TALK


def build_or_filter(content_ids: list, feed_ids: list) -> list:
    return list(dict.fromkeys(content_ids + feed_ids))


def _extract_answer_and_sources(data: Any) -> tuple[str, list]:
    if isinstance(data, dict):
        answer = data.get("answer") or "I don't know"
        sources = data.get("chunks") or data.get("sources") or []
        return str(answer)[:1800], sources

    if isinstance(data, str):
        return data[:1800], []

    raise TypeError(
        f"Unexpected ZymeRag response type: {type(data).__name__}"
    )


async def _get_source_ids(server_id: str, channel_id: str):
    try:
        result = await get_channel_knowledge_sources(
            server_id,
            channel_id
        )

        if result:
            content_ids = [
                row["content_id"]
                for row in result
                if row.get("content_id")
            ]

            feed_ids = [
                row["feed_id"]
                for row in result
                if row.get("feed_id")
            ]

        else:
            content_ids = await get_content_ids(server_id)
            feed_ids = await get_feed_ids(server_id)

    except Exception as e:
        print(f"[WARN] DB fetch content/feed ids failed: {e}")
        content_ids, feed_ids = [], []

    return content_ids, feed_ids


async def _query_zymerag(question: str, ids: list):
    client = get_zymerag_client()
    params = [
        ("question", question),
        *[("ids", str(id)) for id in ids]
    ]
    response = await client.request(
        "GET",
        QUERY_ENDPOINT,
        params=params,
        timeout=QUERY_TIMEOUT
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    data = response.json()
    answer = data.get("answer") if isinstance(data, dict) else data
    return str(answer or "I don't know")[:1800]


async def query_graphlit(
    server_id: str,
    channel_id: str,
    question: str,
    language: str = "english",
    tone: str = "professional",
    prv_messages: str = "",
) -> tuple[str, list]:

    print(
        f"Query Graphlit Called WITH Language: {language}, Tone: {tone}"
    )

    if is_small_talk(question):
        return "Hello! How can I help you today?", []

    content_ids, feed_ids = await _get_source_ids(
        server_id,
        channel_id
    )

    if not content_ids and not feed_ids:
        return "No knowledge base found for this server.", []

    try:
        ids = build_or_filter(content_ids, feed_ids)
        result = await _query_zymerag(
            question=question,
            ids=ids
        )
        if result is None:
            return "I don't know", []

        return result, []

    except Exception as e:
        print(f"[WARN] Failed to query knowledge base: {e}")
        return "I don't know", []


async def query_graphlit_without_language(
    server_id: str,
    channel_id: str,
    question: str,
    prv_messages: str = "",
) -> tuple[str, list]:

    return await query_graphlit(
        server_id=server_id,
        channel_id=channel_id,
        question=question
    )


async def query_graphlit_web(
    server_id: str,
    question: str,
    language: str = "english",
    tone: str = "professional",
    prv_messages: str = "",
    max_results: int = 5,
) -> tuple[str, list]:
    print("Query Web Called")
    if is_small_talk(question):
        return "Hello! How can I help you today?", []
    try:
        client = get_zymerag_client()
        response = await client.request(
            "GET",
            WEB_SEARCH_ENDPOINT,
            params={
                "question": question,
                "max_results": max_results
            },
            timeout=QUERY_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        answer, sources = _extract_answer_and_sources(data)
        if not sources or answer == "I don't know":
            return (
                "I could not find sufficient information from web search "
                "for this query."
            ), []
        return answer, sources

    except Exception as exc:
        print(f"[ERROR] query_graphlit_web: {exc}")
        return (
            "Sorry, web search is temporarily unavailable. Please try again."
        ), []