from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.exceptions import validation_exception_handler
from app.routes import router
from app.startup import lifespan

app = FastAPI(title="Lottery Settlement Service", lifespan=lifespan)

app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(router)