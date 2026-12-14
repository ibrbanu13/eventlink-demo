from app.database.connection import engine
from app.database.base import Base

from app.database.models import User, Event, RSVP, Club


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    init_db()