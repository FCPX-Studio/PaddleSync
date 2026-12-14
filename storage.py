"""
Download storage (Cloudflare R2, public bucket). PaddleSync is the only service that knows its base URL:
it builds each version's public URL, stores it (ProductVersion.download_url) and reads the file's size.

A file is at DOWNLOAD_STORAGE_BASE_URL + "/" + the custom_data `download` path, each path segment
percent-encoded (spaces -> %20). Readers (DataAPI, EmailTalker, website) link the stored URL as is.
"""
from urllib.parse import quote

import httpx

from config import settings
from logger import logger

# A product webhook waits for this, keep it short: a missing size is not an error
TIMEOUT_SECONDS = 5.0


def download_url(path: str) -> str:
    """
    Public URL of a file in the download storage, stored as ProductVersion.download_url

    Args:
        path (str): custom_data `download`, relative to DOWNLOAD_STORAGE_BASE_URL

    Returns:
        str: e.g. "https://download.fcpxstudio.shop/light%20leaks/Light%20Leaks.zip"
    """
    return f"{settings.DOWNLOAD_STORAGE_BASE_URL.rstrip('/')}/{quote(path, safe='/')}"


async def fetch_download_size(url: str, transport: httpx.AsyncBaseTransport | None = None) -> int | None:
    """
    Size of a file in the download storage, from the Content-Length of a HEAD request.
    Never raises: the product is synced anyway, without a size (ProductVersion.download_size NULL).

    Args:
        url (str): The file's public URL (download_url)
        transport (httpx.AsyncBaseTransport | None): For tests (httpx.MockTransport)

    Returns:
        int | None: Size in bytes, None if the file is missing, the storage unreachable, or no
            Content-Length was sent
    """
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, follow_redirects=True, transport=transport) as client:
            response = await client.head(url)
        response.raise_for_status()
        size = int(response.headers["content-length"])
        if size < 0:
            raise ValueError(f"negative Content-Length {size}")
        return size
    except (httpx.HTTPError, KeyError, ValueError) as e:
        logger.warning("No download size for %s: %s", url, str(e) or type(e).__name__)
        return None
