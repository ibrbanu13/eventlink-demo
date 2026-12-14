from fastapi import APIRouter

router = APIRouter(prefix="/rsvps", tags=["RSVPs"])

@router.get("/")
def get_rsvps():
    return []