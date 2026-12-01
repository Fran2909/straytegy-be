from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.sicurezza import crea_token_accesso, password_giusta, utente_corrente
from app.db.database import get_db
from app.modelli.utente import UtenteDB
from app.schemi.utente import CittadinoNuovo, LoginRichiesta, TokenRisposta, Utente
from app.servizi import utente_service


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/sign-up/cittadino", status_code=status.HTTP_201_CREATED)
def registra_cittadino(dati: CittadinoNuovo, db: Session = Depends(get_db)) -> Utente:
    try:
        return utente_service.crea_cittadino(dati, db)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email, codice fiscale o username già presente.")

@router.post("/login")
def login(dati: LoginRichiesta, db: Session = Depends(get_db)) -> TokenRisposta:
    utente = utente_service.autentica_utente(dati,db)
    
    if utente is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username o password sbagliati")
    
    if not password_giusta(dati.password, utente.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username o password sbagliati")
    
    if utente.stato != "attivo":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account sospeso.")

    return TokenRisposta(access_token=crea_token_accesso(utente.id, utente.ruolo))

@router.get("/me")
def profilo_personale(utente: UtenteDB = Depends(utente_corrente)) -> Utente:
    return utente