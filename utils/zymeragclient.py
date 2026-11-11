import os
import httpx

_client: httpx.AsyncClient | None = None

async def init_zymerag_client():
    global _client
    _client = httpx.AsyncClient(
        base_url=os.getenv("ZYMERAG_URL"),
        timeout=httpx.Timeout(30.0),
        limits=httpx.Limits(
            max_connections=100,
            max_keepalive_connections=20,
            keepalive_expiry=30
        )
    )

async def close_zymerag_client():
    global _client
    if _client:
        await _client.aclose()
        _client = None

def get_zymerag_client() -> httpx.AsyncClient:
    if _client is None:
        raise RuntimeError("ZymeRag client is not initialized")
    return _client