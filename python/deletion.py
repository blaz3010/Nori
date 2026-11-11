import sys
import os
import httpx
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dbhelper.db_helper import *
from dotenv import load_dotenv
from utils.zymeragclient import get_zymerag_client

load_dotenv()
env_id = os.getenv("GRAPHLIT_ENVIRONMENT_ID")
org_key = os.getenv("GRAPHLIT_ORGANIZATION_ID") or os.getenv("GRAPHLIT_ORGANIZATION_KEY")
jwt_secret = os.getenv("GRAPHLIT_JWT_SECRET")
zymerag_url = os.getenv("ZYMERAG_URL")
async def delete_content_graphlit(content_id: str) -> bool:
    try:
        client = get_zymerag_client()
        response = await client.request(
            "DELETE",
            "/delete/delete_content",
            data={"id":content_id}
        )
        response.raise_for_status()
        data=response.json()
        if data.get("status") != "success":
            print(f"[delete_content_graphlit] No response for content_id: {content_id}")
            return False
        print(f"[delete_content_graphlit] Deleted content: {content_id}")
        return True
    except Exception as e:
        print(f"[delete_content_graphlit] Failed to delete content {content_id}: {e}")
        return False


async def delete_feed_graphlit(feed_id: str) -> bool:
    try:
        client = get_zymerag_client()
        response = await client.request(
            "DELETE",
            "/delete/delete_content",
            data={"id":feed_id}
        )
        response.raise_for_status()
        data=response.json()
        if data.get("status") != "success":
            print(f"[delete_feed_graphlit] No response for feed_id: {feed_id}")
            return False
        print(f"[delete_feed_graphlit] Deleted feed: {feed_id}")
        return True
    except Exception as e:
        print(f"[delete_feed_graphlit] Failed to delete feed {feed_id}: {e}")
        return False