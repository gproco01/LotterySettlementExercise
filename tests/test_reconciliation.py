import pytest

from app.reconciliation import reconcile


@pytest.mark.asyncio
async def test_reconciliation_report(ledger, valid_event):
    duplicate = valid_event.copy()

    failed = valid_event.copy()
    failed["event_id"] = "evt_2"
    failed["status"] = "failed"

    invalid = valid_event.copy()
    invalid["event_id"] = ""
    invalid["amount"] = -1

    report = await reconcile(
        [
            valid_event,
            duplicate,
            failed,
            invalid,
        ],
        ledger,
    )

    assert report["total_events"] == 4
    assert report["accepted"] == 2
    assert report["duplicates"] == 1
    assert report["rejected"] == 1

    assert report["settled_total"] == 10

    assert report["settled_by_draw"] == {
        "DRAW-1": 10
    }

    assert len(report["issues"]) == 1