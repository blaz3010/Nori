from zymerag.DocsIngestion.AudioVideoIngestion import ingestvideo
from zymerag.DocsIngestion.ImageIngestion import ingestimage
from zymerag.DocsIngestion.TextIngestion import ingest_raw_text
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from io import BytesIO
import docx2txt
from graphlit import Graphlit
from dbhelper.db_helper import *
import base64
from dotenv import load_dotenv
from graphlit_api import *
from zymerag.WebsiteIngestion import ingest_website 
from zymerag.DocsIngestion.PdfIngestion import ingest_pdf
load_dotenv()
env_id = os.getenv("GRAPHLIT_ENVIRONMENT_ID")
org_key = os.getenv("GRAPHLIT_ORGANIZATION_ID") or os.getenv("GRAPHLIT_ORGANIZATION_KEY")
jwt_secret = os.getenv("GRAPHLIT_JWT_SECRET")
graphlit = Graphlit(
    environment_id=env_id,
    organization_id=org_key,
    jwt_secret=jwt_secret,
)

def read_word(file):
    try:
        if isinstance(file, BytesIO):
            file.seek(0)
            text = docx2txt.process(file)
        elif isinstance(file, str):
            text = docx2txt.process(file)
        else:
            raise ValueError("file must be a file path or BytesIO object")
        if not text or not text.strip():
            raise ValueError("No text extracted from Word document")
        return text.lower()
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Failed to read Word file: {e}")


async def add_url_graphlit(server_id: str, url: str):
    try:
        content_id=await ingest_website(url)
        print(f"[{server_id}] URL ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed to ingest {url}: {e}")
        return 0


async def add_pdf_graphlit(server_id: str, pdf):
    try:
        content_id =await ingest_pdf(pdf)
        print(f"[{server_id}] PDF ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_text_graphlit(server_id: str, faq_text: str):
    try:
        content_id = await ingest_raw_text(faq_text,server_id)
        print(f"[{server_id}] Text ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_website_graphlit(server_id: str, url: str):
    try:
        feed_id=await ingest_website(url)
        print(f"[DEBUG] Feed created: {feed_id} for server: {server_id}")
        return feed_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_word_graphlit(server_id: str, file):
    try:
        content_id = await ingest_pdf(file)
        print(f"[{server_id}] Word doc ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_image_graphlit(server_id: str, file, ext: str = "jpg"):
    try:
        content_id = await ingestimage(file)
        print(f"[{server_id}] Image ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0


async def add_video_graphlit(server_id: str, file, filename: str = "upload"):
    try:
        content_id = await ingestvideo(file, filename)
        print(f"[{server_id}] Audio/video ingested -> {content_id}")
        return content_id
    except Exception as e:
        print(f"[{server_id}] Failed to ingest {filename}: {e}")
        return 0


async def add_github_repo_graphlit(server_id: str, repo_url: str, personal_access_token: str | None = None):
    try:
        parts = repo_url.rstrip("/").split("/")
        repo_name = parts[-1]
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]
        repo_owner = parts[-2]
        token_str = (personal_access_token or "").strip()
        if token_str.lower() in {"", "null", "undefined"}:
            token_str = ""
        env_token = (os.environ.get("GITHUB_PERSONAL_ACCESS_TOKEN") or "").strip()
        token = token_str or env_token or None
        github_kwargs = {
            "repository_owner": repo_owner,
            "repository_name": repo_name,
        }
        if token:
            github_kwargs["authentication_type"] = GitHubAuthenticationTypes.PERSONAL_ACCESS_TOKEN
            github_kwargs["personal_access_token"] = token

        response = await graphlit.client.create_feed(
            feed=FeedInput(
                name=f"f{repo_name}-{server_id}",
                type=FeedTypes.SITE,
                site=SiteFeedPropertiesInput(
                    type=FeedServiceTypes.GIT_HUB,
                    is_recursive=True,
                    github=GitHubFeedPropertiesInput(**github_kwargs),
                ),
            )
        )
        result = response.create_feed
        feed_id = result.id
        return feed_id

    except Exception as e:
        print(f"[{server_id}] Failed: {e}")
        return 0