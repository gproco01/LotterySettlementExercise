from fastapi.testclient import TestClient

from app.main import app
from app.dependencies import ledger


client = TestClient(app)


def setup_function():
    ledger.reset()


def test_post_settlement():
    response = client.post(
        "/settlements",
        json={
            "event_id": "evt_1",
            "ticket_id": "T1",
            "player_id": "P1",
            "draw_id": "DRAW-1",
            "amount": 10,
            "currency": "EUR",
            "status": "settled",
            "source": "terminal",
            "created_at": 1,
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "accepted"


def test_duplicate():
    event = {
        "event_id": "evt_1",
        "ticket_id": "T1",
        "player_id": "P1",
        "draw_id": "DRAW-1",
        "amount": 10,
        "currency": "EUR",
        "status": "settled",
        "source": "terminal",
        "created_at": 1,
    }

    client.post("/settlements", json=event)

    response = client.post("/settlements", json=event)

    assert response.status_code == 200
    assert response.json()["status"] == "duplicate"


def test_invalid_event():
    response = client.post(
        "/settlements",
        json={
            "event_id": "",
            "ticket_id": "T1",
            "player_id": "P1",
            "draw_id": "DRAW-1",
            "amount": -5,
            "currency": "USD",
            "status": "bad",
            "source": "terminal",
            "created_at": 1,
        },
    )

    assert response.status_code == 422


def test_summary():
    client.post(
        "/settlements",
        json={
            "event_id": "evt_1",
            "ticket_id": "T1",
            "player_id": "P1",
            "draw_id": "DRAW-1",
            "amount": 10,
            "currency": "EUR",
            "status": "settled",
            "source": "terminal",
            "created_at": 1,
        },
    )

    response = client.get("/settlements/summary?draw_id=DRAW-1")

    assert response.status_code == 200

    body = response.json()

    assert body["settled_total"] == 10
    assert body["total_events"] == 1
    assert body["settled_events"] == 1


def test_reconcile_endpoint():
    event = {
        "event_id": "evt_1",
        "ticket_id": "T1",
        "player_id": "P1",
        "draw_id": "DRAW-1",
        "amount": 10,
        "currency": "EUR",
        "status": "settled",
        "source": "terminal",
        "created_at": 1,
    }

    response = client.post(
        "/reconcile",
        json=[event, event],
    )

    assert response.status_code == 200

    report = response.json()

    assert report["accepted"] == 1
    assert report["duplicates"] == 1


def test_reset_endpoint():
    response = client.delete("/ledger/reset")

    assert response.status_code == 204