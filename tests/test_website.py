import asyncio

import httpx
import pytest

from config import settings
from website import revalidate_catalog


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr(settings, "WEB_REVALIDATE_URL", "https://site.test/api/revalidate")
    monkeypatch.setattr(settings, "REVALIDATE_SECRET", "s3cret")


def revalidate_with(handler) -> bool:
    return asyncio.run(revalidate_catalog(transport=httpx.MockTransport(handler)))


def test_posts_with_bearer_secret(configured):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert str(request.url) == "https://site.test/api/revalidate"
        assert request.headers["authorization"] == "Bearer s3cret"
        return httpx.Response(200, json={"revalidated": True})

    assert revalidate_with(handler) is True


@pytest.mark.parametrize("status", [401, 500, 503])
def test_error_status_is_not_raised(configured, status):
    assert revalidate_with(lambda request: httpx.Response(status)) is False


def test_network_error_is_not_raised(configured):
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unreachable")

    assert revalidate_with(handler) is False


def test_not_configured_makes_no_call(monkeypatch):
    monkeypatch.setattr(settings, "WEB_REVALIDATE_URL", "")

    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("no request expected")

    assert revalidate_with(handler) is False
