from typing import Literal
from enum import Enum
from pydantic import BaseModel, Field, field_validator

class EventStatus(str, Enum):
    SETTLED = "settled"
    FAILED = "failed"
    REVERSED = "reversed"

class SettlementEvent(BaseModel):
    event_id: str = Field(..., min_length=1)
    ticket_id: str = Field(..., min_length=1)
    player_id: str = Field(..., min_length=1)
    draw_id: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    currency: Literal["EUR"]
    status: EventStatus
    source: Literal["terminal", "payment_gateway"]
    created_at: int = Field(..., gt=0)

    @field_validator("event_id","ticket_id","player_id","draw_id","currency","source",)
    @classmethod
    def validate_strings(cls, value: str):
        if not value.strip():
            raise ValueError("must not be empty")
        return value