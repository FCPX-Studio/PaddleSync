"""
Website catalog cache: the site caches the DataAPI catalog (version, download, prices) for 5 minutes.
After a product or price is written, PaddleSync asks it to drop that cache (POST /api/revalidate on the
Web repo), so a new version never sits behind an old download link.
"""
import httpx

from config import settings
from logger import logger

# A product / price event waits for this, keep it short: the site's 5-minute refresh is the fallback
TIMEOUT_SECONDS = 5.0


async def revalidate_catalog(transport: httpx.AsyncBaseTransport | None = None) -> bool:
    """
    Clear the website's catalog cache. Never raises: the event is applied anyway.

    Args:
        transport (httpx.AsyncBaseTransport | None): For tests (httpx.MockTransport)

    Returns:
        bool: True if the site confirmed, False if not configured or the call failed (logged)
    """
    if not settings.WEB_REVALIDATE_URL or not settings.REVALIDATE_SECRET:
        return False
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=transport) as client:
            response = await client.post(
                settings.WEB_REVALIDATE_URL,
                headers={"authorization": f"Bearer {settings.REVALIDATE_SECRET}"},
            )
        response.raise_for_status()
        return True
    except httpx.HTTPError as e:
        logger.warning("Website catalog not revalidated (%s): %s", settings.WEB_REVALIDATE_URL, str(e) or type(e).__name__)
        return False
