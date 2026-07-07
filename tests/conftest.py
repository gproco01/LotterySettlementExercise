import pytest

from app.ledger import SettlementLedger


@pytest.fixture
def ledger():
    return SettlementLedger()


@pytest.fixture
def valid_event():
    return {
        "event_id": "evt_1",
        "ticket_id": "T-1001",
        "player_id": "player-1",
        "draw_id": "DRAW-1",
        "amount": 10.0,
        "currency": "EUR",
        "status": "settled",
        "source": "terminal",
        "created_at": 1000,
    }