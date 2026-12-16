from fastapi import FastAPI
from app.routers import events, rsvps, users, clubs, ai
from sqlalchemy import text
from app.database.connection import engine

app = FastAPI(title="EventLink API")

app.include_router(events.router)
app.include_router(rsvps.router)
app.include_router(users.router)
app.include_router(clubs.router)
app.include_router(ai.router)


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