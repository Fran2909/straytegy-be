from fastapi import APIRouter

from app.schemi.utente import Utente


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/sign-up")
def registra_utente() -> list[Utente]:
    return []