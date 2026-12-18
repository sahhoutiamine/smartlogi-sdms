from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exception_handlers import register_exception_handlers
from app.api import api_router


from app.core.logging import setup_logging

from app.core.middleware import log_requests

from app.core.exception_handlers import (
    unexpected_exception_handler
)

import app.core.models

setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Smart Delivery Management System for parcel tracking, "
        "courier assignment and delivery lifecycle management "
        "in Morocco."
    ),
    debug=settings.DEBUG
)

app.middleware("http")(log_requests)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler
)

register_exception_handlers(app)


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)


@app.get("/", tags=["System"])
def root():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.APP_ENV
    }


@app.get("/health", tags=["System"])
def health(db: Session = Depends(get_db)):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )