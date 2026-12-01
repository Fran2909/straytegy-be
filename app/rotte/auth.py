from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemi.utente import CittadinoNuovo, Utente
from app.servizi import utente_service


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/sign-up/cittadino", status_code=status.HTTP_201_CREATED)
def registra_cittadino(dati: CittadinoNuovo, db: Session = Depends(get_db)) -> Utente:
    try:
        return utente_service.crea_cittadino(dati, db)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email, codice fiscale o username già presente.")
    