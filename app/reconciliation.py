import asyncio
from pydantic import ValidationError
from collections import defaultdict
from app.models import EventStatus, SettlementEvent

async def _process_single_event(index: int, raw_event: dict, ledger) -> dict:

    event_id = raw_event.get("event_id")
    
    try:
        event = SettlementEvent.model_validate(raw_event)
        result = await ledger.ingest(event)

        if result["status"] == "accepted":
            is_settled = (event.status == EventStatus.SETTLED)
            return {
                "type": "accepted",
                "amount": event.amount if is_settled else 0.0,
                "draw_id": event.draw_id if is_settled else None
            }
            
        elif result["status"] == "duplicate":
            return {"type": "duplicate"}
            
        else:
            return {
                "type": "rejected",
                "issue": {
                    "index": index,
                    "event_id": event_id,
                    "errors": [result["message"]],
                }
            }

    except ValidationError as exc:
        errors = [f"{err['loc'][0]}: {err['msg']}" for err in exc.errors()]
        return {
            "type": "rejected",
            "issue": {
                "index": index,
                "event_id": event_id,
                "errors": errors,
            }
        }

async def reconcile(events: list, ledger) -> dict:
    total_events = len(events)
    accepted = 0
    duplicates = 0
    rejected = 0
    settled_total = 0.0
    settled_by_draw = defaultdict(float)
    issues = []

    tasks = [
        _process_single_event(index, raw_event, ledger)
        for index, raw_event in enumerate(events)
    ]
    
    results = await asyncio.gather(*tasks)

    for res in results:
        if res["type"] == "accepted":
            accepted += 1
            if res.get("draw_id"):
                settled_total += res["amount"]
                settled_by_draw[res["draw_id"]] += res["amount"]
                
        elif res["type"] == "duplicate":
            duplicates += 1
            
        elif res["type"] == "rejected":
            rejected += 1
            issues.append(res["issue"])

    return {
        "total_events": total_events,
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected,
        "settled_total": settled_total,
        "settled_by_draw": dict(sorted(settled_by_draw.items())),
        "issues": issues
    }