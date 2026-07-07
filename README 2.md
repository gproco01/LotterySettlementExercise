# Take-Home Technical Test: Lottery Settlement Reconciliation Service

Thank you for taking the time to complete this take-home exercise. This
challenge is designed to evaluate practical Python backend development:
FastAPI, data validation, SQL-style correctness thinking, idempotency,
concurrency, and focused tests.

This task is intentionally aligned with finance-like lottery workflows. The
focus is less on framework trivia and more on correctness: validating payment
settlements, preventing double-processing, reconciling totals, and returning
clear operational reports.

Suggested effort: about 3 hours. If you run out of time, stop after the core
requirements and briefly note what you would do next.

You are welcome to use AI tools (e.g. ChatGPT, Copilot, Cursor) to help you.

---

## The Problem

A lottery retail network sends settlement events after tickets are sold. Events
come from two upstream systems:

- `terminal` events from retail terminals.
- `payment_gateway` events from payment processing.

Each event represents a settlement attempt for a sold ticket. The same event
may be retried, and duplicate processing must be safe.

Each event contains:

```json
{
  "event_id": "evt_001",
  "ticket_id": "T-1001",
  "player_id": "player-1",
  "draw_id": "DRAW-2026-0625",
  "amount": 5.0,
  "currency": "EUR",
  "status": "settled",
  "source": "terminal",
  "created_at": 1000
}
```

Valid statuses are:

- `settled`
- `failed`
- `reversed`

Only `settled` events count toward settled totals.

---

## What to Build

**1. Load data**

Read the provided `settlements.json`. Treat it as your local data store. No
external database is required.

**2. Validate events**

Validate each event with clear error messages:

- `event_id`, `ticket_id`, `player_id`, `draw_id`, `currency`, `status`, and
  `source` must be non-empty strings.
- `amount` must be a positive number.
- `currency` must be `EUR`.
- `status` must be one of `settled`, `failed`, `reversed`.
- `created_at` must be an integer timestamp.

Invalid events should be rejected and reported; they should not affect totals.

**3. Idempotent ingest**

Build an in-memory ledger that supports ingesting events one at a time.

Requirements:

- `event_id` is the idempotency key.
- If the same `event_id` is ingested again, it must be treated as a safe no-op.
- The response should make it clear whether the event was accepted, rejected,
  or ignored as a duplicate.
- Do not count duplicate `event_id` values twice.

**4. Reconciliation report**

Create a function that processes a list of events and returns:

```python
{
    "total_events": 12,
    "accepted": 8,
    "duplicates": 2,
    "rejected": 2,
    "settled_total": 125.5,
    "settled_by_draw": {
        "DRAW-2026-0625": 100.5,
        "DRAW-2026-0626": 25.0
    },
    "issues": [
        {"index": 7, "event_id": "evt_bad", "errors": ["amount must be positive"]}
    ]
}
```

Use a deterministic order for report fields and issues.

**5. Async external checks**

Before accepting a non-duplicate event, simulate two external checks:

```python
import asyncio

async def check_ticket_exists(ticket_id: str) -> bool:
    await asyncio.sleep(0.05)
    return True

async def check_draw_open(draw_id: str) -> bool:
    await asyncio.sleep(0.05)
    return True
```

Requirements:

- Run both checks concurrently with `asyncio.gather`.
- If either check fails, reject the event with a clear reason.
- Add a test proving the two checks run concurrently (roughly 50ms, not 100ms).

**6. REST API**

Build a FastAPI service with:

- `POST /settlements` — ingest one settlement event.
  - `201 Created` when accepted.
  - `200 OK` when ignored as a duplicate idempotency key.
  - `422 Unprocessable Entity` for validation errors.
- `GET /settlements/summary?draw_id=DRAW-2026-0625`
  - Returns totals for one draw.
- `POST /reconcile`
  - Accepts a JSON list of events and returns the reconciliation report.

Storage may be in-memory.

**7. Tests**

Write tests covering:

- A valid event is accepted.
- Each validation rule has at least one failing test.
- Duplicate `event_id` is ignored and not counted twice.
- Only `settled` events affect settled totals.
- `reversed` and `failed` events are accepted but do not increase settled
  totals.
- Reconciliation report counts accepted, duplicate, rejected, and settled
  totals correctly.
- Async checks run concurrently.
- API returns the expected status codes for accepted, duplicate, invalid, and
  reconciliation requests.

**8. Brief SQL/idempotency note**

In your README response or comments, include a short PostgreSQL sketch:

- An `settlement_events` table.
- The unique constraint or primary key that guarantees idempotency.
- Where the transaction boundary should be in `POST /settlements`.
- How you would use `INSERT ... ON CONFLICT DO NOTHING` or equivalent.

You do not need to implement a real database. We want to see your reasoning.

---

## Core Requirements

- Clear validation with useful error messages.
- Correct idempotency by `event_id`.
- Correct settlement totals by draw.
- Concurrent async checks with `asyncio.gather`.
- Working FastAPI endpoints with sensible status codes.
- Focused automated tests, including API-level tests.
- Short SQL/idempotency note.

## What We Look For

- Correctness under retries and duplicate events.
- Clear separation between validation, ledger/reconciliation logic, async
  checks, and API code.
- Practical transaction/idempotency reasoning.
- Clean, typed Python.
- Tests that cover failure paths, not only the happy path.

## What to Submit

- A zip or Git repository containing your solution.
- At minimum: your Python source file(s), test file(s), and `settlements.json`.
- Include a `pyproject.toml` or `requirements.txt` so we can install
  dependencies and run your code with one or two commands.

## Next Step

Once you have finished, we will arrange a short, informal conversation where
you can walk us through your solution and share how you approached it.
