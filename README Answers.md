**Created by Georgios Procopi**

**Instructions**
Ensure you have Python 3.11+ installed
# 1. Create the virtual environment
python -m venv .venv

# 2. Activate the virtual environment
Windows: .\.venv\Scripts\Activate.ps1
Linux: source .venv/bin/activate
# 3. Install dependencies
pip install -r requirements.txt

**Run Tests**
python -m pytest

**Run API server**
uvicorn app.main:app
*When the server starts it automaticaly read the settlements.json file and add the events in the ledger. To empty the ledger call the endpoint DELETE /ledger/reset


**Table Design**

```python
CREATE TABLE settlement_events (
    event_id TEXT PRIMARY KEY, -- Guarantees  uniqueness
    ticket_id TEXT NOT NULL,
    player_id TEXT NOT NULL,
    draw_id TEXT NOT NULL,
    amount NUMERIC(10, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL CHECK (currency = 'EUR'),
    status VARCHAR(10) NOT NULL CHECK (status IN ('settled', 'failed', 'reversed')),
    source VARCHAR(20) NOT NULL CHECK (source IN ('terminal', 'payment_gateway')),
    created_at BIGINT NOT NULL,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Optimize GET /settlements/summary?draw_id=... 
CREATE INDEX idx_settlement_events_draw_summary 
ON settlement_events (draw_id, status, amount);
```

draw_id could be a foreign key to the draw table
player_id could be a foreign key to the player table
ticket_id probably should be unique( or unigue together the draw_id) and could be a foreign key to a tickets table

**Transaction Boundary**

The transaction for POST /settlements should begin immediately before inserting the event and committing any related updates (for example settlement totals). If any step fails, the entire transaction should be rolled back so that no partial changes are persisted.

**INSERT INTO**

```python
INSERT INTO settlement_events (
    event_id, ticket_id, player_id, draw_id, amount, currency, status, source, created_at
) VALUES (
    :event_id, :ticket_id, :player_id, :draw_id, :amount, :currency, :status, :source, :created_at
)
ON CONFLICT (event_id) DO NOTHING
RETURNING event_id;
```

New Event: The row is written, and the query returns a row containing the event_id. The API responds with 201 Created.

Duplicate: The unique constraint(primary key) on event_id is tripped. Postgres catches it, cleanly skips the insert via DO NOTHING, and returns an empty result set (0 rows). The API detects the empty return and responds with 200 OK.