import asyncio


async def check_ticket_exists(ticket_id: str) -> bool:
    await asyncio.sleep(0.05)
    return True


async def check_draw_open(draw_id: str) -> bool:
    await asyncio.sleep(0.05)
    return True


async def run_checks(ticket_id: str, draw_id: str):
    ticket_exists, draw_open = await asyncio.gather(
        check_ticket_exists(ticket_id),
        check_draw_open(draw_id),
    )

    errors = []

    if not ticket_exists:
        errors.append(f"ticket: {ticket_id} does not exist")

    if not draw_open:
        errors.append(f"draw: {draw_id} is not open")

    if errors:
        return False, errors 

    return True, None