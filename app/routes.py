from fastapi import APIRouter, HTTPException, Response, status
from fastapi.responses import JSONResponse

from app.dependencies import ledger
from app.models import SettlementEvent
from app.reconciliation import reconcile

router = APIRouter()

@router.post("/settlements")
async def create_settlement(event: SettlementEvent):
    result = await ledger.ingest(event)

    if result["status"] == "accepted":
        return JSONResponse(
            status_code=201,
            content=result,
        )

    if result["status"] == "duplicate":
        return JSONResponse(
            status_code=200,
            content=result,
        )

    raise HTTPException(
        status_code=422,
        detail=result["message"],
    )


@router.get("/settlements/summary")
def settlement_summary(draw_id: str):
    return ledger.get_summary(draw_id)


@router.post("/reconcile")
async def reconcile_events(events: list[dict]):
    return await reconcile(events, ledger)


@router.delete("/ledger/reset", status_code=status.HTTP_204_NO_CONTENT)
async def reset_ledger():
    ledger.reset()

    return Response(status_code=status.HTTP_204_NO_CONTENT)