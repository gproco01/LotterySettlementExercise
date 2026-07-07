import time
import pytest

from app.checks import run_checks


@pytest.mark.asyncio
async def test_async_checks_run_concurrently():
    start = time.perf_counter()

    await run_checks("T-1001", "DRAW-1")

    elapsed = time.perf_counter() - start


    # Both sleep 50ms, so together they should be around 50ms,not 100ms.
    assert elapsed >= 0.05
    assert elapsed < 0.09