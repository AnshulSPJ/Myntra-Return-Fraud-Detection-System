from fastapi import APIRouter
from backend.database import get_db
from backend.services import user_service

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("")
def list_users():
    with get_db() as conn:
        return user_service.get_all_users(conn)


@router.get("/{user_id}")
def get_user(user_id: int):
    with get_db() as conn:
        profile = user_service.get_user_profile(conn, user_id)
        trust = user_service.get_user_trust_score(conn, user_id)
        return {"profile": profile, "trust_score": trust}


@router.get("/{user_id}/summary")
def get_user_summary(user_id: int):
    with get_db() as conn:
        return user_service.get_user_summary(conn, user_id)
