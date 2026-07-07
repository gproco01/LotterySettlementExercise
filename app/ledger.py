import asyncio
from collections import defaultdict

from app.checks import run_checks
from app.models import EventStatus, SettlementEvent


class SettlementLedger:
    def __init__(self):
        self.events: dict[str, SettlementEvent] = {}
        self.settled_by_draw = defaultdict(float)
        self.events_by_draw = defaultdict(lambda: {"total": 0, "settled": 0})
        self._lock = asyncio.Lock()

    def reset(self):
        self.events.clear()
        self.settled_by_draw.clear()
        self.events_by_draw.clear()

    async def  ingest(self, event: SettlementEvent):
        if event.event_id in self.events:
            return {
                "status": "duplicate",
                "message": "Event already processed or currently processing."
            }

        passed, reason = await run_checks(
            event.ticket_id,
            event.draw_id
        )

        if not passed:
            return {
                "status": "rejected",
                "message": reason
            }
        

        async with self._lock:
            if event.event_id in self.events:
                return {
                    "status": "duplicate",
                    "message": "Event already processed."
                }
       
            self.events[event.event_id] = event
            self.events_by_draw[event.draw_id]["total"] += 1
    
            if event.status == EventStatus.SETTLED:
                self.settled_by_draw[event.draw_id] += event.amount
                self.events_by_draw[event.draw_id]["settled"] += 1

        return {
            "status": "accepted",
            "message": "Event accepted."
        }

    def get_summary(self, draw_id: str):
        events = self.events_by_draw[draw_id]
        
        return {
            "draw_id": draw_id,
            "settled_total": self.settled_by_draw.get(draw_id, 0.0),
            "total_events": events["total"],
            "settled_events": events["settled"]
        }