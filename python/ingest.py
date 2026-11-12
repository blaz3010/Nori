import sys
import os
import httpx
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dbhelper.db_helper import *
from dotenv import load_dotenv
from utils.zymeragclient import get_zymerag_client

load_dotenv()

zymerag_url = os.getenv("ZYMERAG_URL")


INGEST_URL_ENDPOINT = "/ingest/ingest_website"
INGEST_PDF_ENDPOINT = "/ingest/ingest_pdf"
INGEST_TEXT_ENDPOINT = "/ingest/ingest_raw_text"
INGEST_IMAGE_ENDPOINT = "/ingest/ingest_image"
INGEST_VIDEO_ENDPOINT = "/ingest/ingest_video"


INGEST_TIMEOUT = httpx.Timeout(180.0)


async def _read_file(file, default_name: str = "upload", default_type: str = "application/octet-stream"):
    if hasattr(file, "read") and hasattr(file, "filename"):
        content = await file.read()
        try:
            await file.seek(0)
        except Exception:
            pass
        return file.filename or default_name, content, file.content_type or default_type
    if isinstance(file, (bytes, bytearray)):
        return default_name, bytes(file), default_type
    if hasattr(file, "getvalue"):
        return default_name, file.getvalue(), default_type
    raise ValueError("Unsupported file type")


async def add_url_graphlit(server_id: str, url: str):
    try:
        client = get_zymerag_client()
        response = await client.request(
            "POST",
            INGEST_URL_ENDPOINT,
            data={"url": url},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for url: {url}")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] URL ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed to ingest {url}: {e}")
        return 0


async def add_pdf_graphlit(server_id: str, pdf):
    try:
        client = get_zymerag_client()
        filename, content, content_type = await _read_file(pdf, "upload.pdf", "application/pdf")
        response = await client.request(
            "POST",
            INGEST_PDF_ENDPOINT,
            files={"file": (filename, content, content_type)},
            data={"name": filename},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for PDF ingestion")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] PDF ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_text_graphlit(server_id: str, faq_text: str):
    try:
        client = get_zymerag_client()
        response = await client.request(
            "POST",
            INGEST_TEXT_ENDPOINT,
            data={"text": faq_text, "name": server_id},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for text ingestion")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] Text ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_website_graphlit(server_id: str, url: str):
    try:
        client = get_zymerag_client()
        response = await client.request(
            "POST",
            INGEST_URL_ENDPOINT,
            data={"url": url},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for website: {url}")
            return 0
        feed_id = data.get("id")
        print(f"[DEBUG] Feed created: {feed_id} for server: {server_id}")
        return feed_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_word_graphlit(server_id: str, file):
    try:
        client = get_zymerag_client()
        filename, content, content_type = await _read_file(
            file,
            "upload.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        response = await client.request(
            "POST",
            INGEST_PDF_ENDPOINT,
            files={"file": (filename, content, content_type)},
            data={"name": filename},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for Word doc ingestion")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] Word doc ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_image_graphlit(server_id: str, file, ext: str = "jpg"):
    try:
        client = get_zymerag_client()
        default_type = "image/png" if ext.lower() == "png" else "image/jpeg"
        filename, content, content_type = await _read_file(file, f"upload.{ext}", default_type)
        response = await client.request(
            "POST",
            INGEST_IMAGE_ENDPOINT,
            files={"file": (filename, content, content_type)},
            data={"name": filename},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for image ingestion")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] Image ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_video_graphlit(server_id: str, file, filename: str = "upload"):
    try:
        client = get_zymerag_client()
        _, content, content_type = await _read_file(file, filename, "video/mp4")
        response = await client.request(
            "POST",
            INGEST_VIDEO_ENDPOINT,
            files={"file": (filename, content, content_type)},
            data={"name": filename},
            timeout=INGEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print(f"[{server_id}] No success response for {filename}")
            return 0
        content_id = data.get("id")
        print(f"[{server_id}] Audio/video ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed to ingest {filename}: {e}")
        return 0


async def add_github_repo_graphlit(server_id: str, repo_url: str, personal_access_token: str | None = None):
    try:
        pass
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0