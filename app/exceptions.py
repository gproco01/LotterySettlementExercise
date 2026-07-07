from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = []

    for err in exc.errors():
        print(err)
        field = err["loc"][1]
        errors.append(f"{field}: {err['msg']}")

    return JSONResponse(
        status_code=422,
        content={
            "status": "rejected",
            "errors": errors,
        },
    )