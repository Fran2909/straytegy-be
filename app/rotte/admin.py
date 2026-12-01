
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.schemi.utente import EnteNuovo, Utente
from app.db.database import get_db
from app.servizi import utente_service

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/ente", status_code=status.HTTP_201_CREATED)
def registra_ente(dati: EnteNuovo, db: Session = Depends(get_db)) -> Utente:
    try:
        return utente_service.crea_ente(dati,db)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email o codice fiscale già presente.")

