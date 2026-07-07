from contextlib import asynccontextmanager
import json
import os

from fastapi import FastAPI

from app.dependencies import ledger
from app.models import SettlementEvent


@asynccontextmanager
async def lifespan(app: FastAPI):
    file_path = "settlements.json"
    
    if os.path.exists(file_path):
        print(f"Loading initial data from {file_path}...")
        with open(file_path, "r") as f:
            raw_data = json.load(f)
            
            for item in raw_data:
                try:
                    event = SettlementEvent.model_validate(item)
                    await ledger.ingest(event)
                except ValueError as exc:
                    errors=[]
                    for err in exc.errors():
                        field = err["loc"][0]
                        errors.append(f"{field}: {err['msg']}")
                    field = err["loc"][0]
                    print(f"Skipping invalid initial event {item.get('event_id')}: {errors}")
        
        print(f"Successfully loaded data. Ledger now tracking {len(ledger.events)} events.")
    else:
        print(f"Warning: {file_path} not found. Starting with an empty ledger.")
        
    yield