import pytest
from pydantic import ValidationError

from app.models import SettlementEvent


def test_empty_event_id(valid_event):
    valid_event["event_id"] = ""

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_empty_ticket_id(valid_event):
    valid_event["ticket_id"] = ""

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_empty_player_id(valid_event):
    valid_event["player_id"] = ""

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_empty_draw_id(valid_event):
    valid_event["draw_id"] = ""

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_amount_negative(valid_event):
    valid_event["amount"] = -5

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_currency_not_eur(valid_event):
    valid_event["currency"] = "USD"

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_invalid_status(valid_event):
    valid_event["status"] = "processing"

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_invalid_source(valid_event):
    valid_event["source"] = "mobile"

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_created_at_not_integer(valid_event):
    valid_event["created_at"] = "today"

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)


def test_created_at_zero(valid_event):
    valid_event["created_at"] = 0

    with pytest.raises(ValidationError):
        SettlementEvent.model_validate(valid_event)