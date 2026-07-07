import pytest

from app.models import SettlementEvent


@pytest.mark.asyncio
async def test_valid_event_is_accepted(ledger, valid_event):
    event = SettlementEvent.model_validate(valid_event)

    result = await ledger.ingest(event)

    assert result["status"] == "accepted"
    assert len(ledger.events) == 1
    assert ledger.settled_by_draw["DRAW-1"] == 10.0


@pytest.mark.asyncio
async def test_duplicate_event_is_ignored(ledger, valid_event):
    event = SettlementEvent.model_validate(valid_event)

    first = await ledger.ingest(event)
    second = await ledger.ingest(event)

    assert first["status"] == "accepted"
    assert second["status"] == "duplicate"

    assert len(ledger.events) == 1
    assert ledger.settled_by_draw["DRAW-1"] == 10.0


@pytest.mark.asyncio
async def test_failed_event_does_not_affect_totals(ledger, valid_event):
    valid_event["status"] = "failed"

    event = SettlementEvent.model_validate(valid_event)

    result = await ledger.ingest(event)

    assert result["status"] == "accepted"
    assert ledger.settled_by_draw.get("DRAW-1", 0) == 0


@pytest.mark.asyncio
async def test_reversed_event_does_not_affect_totals(ledger, valid_event):
    valid_event["status"] = "reversed"

    event = SettlementEvent.model_validate(valid_event)

    result = await ledger.ingest(event)

    assert result["status"] == "accepted"
    assert ledger.settled_by_draw.get("DRAW-1", 0) == 0


@pytest.mark.asyncio
async def test_summary(ledger, valid_event):
    event = SettlementEvent.model_validate(valid_event)

    await ledger.ingest(event)

    summary = ledger.get_summary("DRAW-1")

    assert summary["draw_id"] == "DRAW-1"
    assert summary["total_events"] == 1
    assert summary["settled_events"] == 1
    assert summary["settled_total"] == 10.0