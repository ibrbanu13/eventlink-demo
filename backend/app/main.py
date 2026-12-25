from fastapi import FastAPI
from app.routers import events, rsvps, users, clubs, ai, auth
from sqlalchemy import text
from app.database.connection import engine

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="EventLink API")

app.include_router(events.router)
app.include_router(rsvps.router)
app.include_router(users.router)
app.include_router(clubs.router)
app.include_router(ai.router)
app.include_router(auth.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8081",
        "http://127.0.0.1:8081",
        "https://eventlink-demo-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
)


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