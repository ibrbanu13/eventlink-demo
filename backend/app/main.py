
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database.connection import engine
from app.routers import events, rsvps, users, clubs, recommendations, chatbot
from backend.app.monitoring.metrics import metrics
from backend.app.monitoring.logger import get_logger
from backend.app.monitoring.alerts import check_monitoring_thresholds

app = FastAPI(title="EventLink API")
logger = get_logger("eventlink.api")


@app.middleware("http")
async def monitoring_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        if response.status_code >= 500:
            metrics.record_server_error()

        if request.url.path.startswith("/rsvps") and response.status_code >= 400:
            metrics.record_rsvp_error()

        return response

    except Exception:
        metrics.record_server_error()

        if request.url.path.startswith("/rsvps"):
            metrics.record_rsvp_error()

        logger.exception("Unhandled API request error")

        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )

    finally:
        elapsed = time.perf_counter() - start_time
        metrics.record_response_time(elapsed)

        try:
            check_monitoring_thresholds()
        except Exception:
            logger.exception("Monitoring threshold check failed")


app.include_router(events.router)
app.include_router(rsvps.router)
app.include_router(users.router)
app.include_router(clubs.router)
app.include_router(recommendations.router)
app.include_router(chatbot.router)


@app.get("/")
def root():
    return {"message": "Welcome to EventLink API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/db-test")
def test_database():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}
