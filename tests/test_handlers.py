import asyncio
import json
from pathlib import Path

import pytest

from events import AddToSegment, OrderReady, PaddleEvent
from events.streams import ADD_TO_SEGMENT, ORDERS_READY

import handlers
from repositories.user_repository import UpsertedOrder

FIXTURES = Path(__file__).parent / "fixtures"


class FakePublisher:
    def __init__(self) -> None:
        self.published: list[tuple[str, object]] = []

    async def publish(self, stream: str, event: object) -> str:
        self.published.append((stream, event))
        return "0-1"


class FakeUserRepository:
    def upsert_order(self, transaction) -> UpsertedOrder:
        return UpsertedOrder(order_id=42, log=None)  # type: ignore[arg-type]


@pytest.fixture
def publisher(monkeypatch: pytest.MonkeyPatch) -> FakePublisher:
    fake = FakePublisher()
    monkeypatch.setattr(handlers, "_publisher", fake)
    monkeypatch.setattr(handlers, "user_repository", FakeUserRepository())
    monkeypatch.setattr(handlers.logger, "new_order", lambda log: None, raising=False)
    return fake


def transaction_event() -> PaddleEvent:
    webhook = json.loads((FIXTURES / "transaction.completed.json").read_text())
    return PaddleEvent(paddle_event_id=webhook["event_id"], event_type=webhook["event_type"], payload=webhook["data"])


def test_transaction_completed_publishes_order_ready_and_add_to_segment(publisher: FakePublisher) -> None:
    event = transaction_event()
    assert asyncio.run(handlers.handle_transaction_completed(event)) is True

    streams = [stream for stream, _ in publisher.published]
    assert streams == [ORDERS_READY, ADD_TO_SEGMENT]
    ready, segment = (published for _, published in publisher.published)
    assert isinstance(ready, OrderReady) and ready.order_id == 42
    assert ready.paddle_order_id == event.payload["id"]
    assert isinstance(segment, AddToSegment) and segment.order_id == 42


def test_not_a_purchase_publishes_nothing(publisher: FakePublisher) -> None:
    event = transaction_event()
    payload = {**event.payload, "origin": "subscription_recurring"}
    skipped = PaddleEvent(paddle_event_id=event.paddle_event_id, event_type=event.event_type, payload=payload)
    assert asyncio.run(handlers.handle_transaction_completed(skipped)) is False
    assert publisher.published == []
