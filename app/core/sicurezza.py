from datetime import datetime, timedelta, timezone
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.modelli.utente import UtenteDB
from app.core.config import JWT_SECRET

password_hash = PasswordHash.recommended()

def calcola_hash(password: str) -> str:
    return password_hash.hash(password)

def password_giusta(password: str, impronta: str) -> bool:
    return password_hash.verify(password,impronta)


if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET mancante!")

def crea_token_accesso(id: int) -> str:
    scadenza = datetime.now(timezone.utc) + timedelta(minutes=60)
    dati = {
        "sub": str(id),
        "exp": scadenza,
    }
    return jwt.encode(dati, JWT_SECRET, algorithm="HS256")

controllore = HTTPBearer(auto_error=False)

def utente_corrente(header: HTTPAuthorizationCredentials | None = Depends(controllore), db: Session = Depends(get_db)) -> UtenteDB:
    if header is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Manca il token!")
    
    try:
        dati = jwt.decode(header.credentials, JWT_SECRET, algorithms=["HS256"], options={"require":["exp","sub"]})
        utente = db.get(UtenteDB, int(dati["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        utente = None
    
    if utente is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token non valido!")
    
    if utente.stato != "attivo":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account sospeso.")
    return utente

def richiedi_ruolo(ruolo_ammesso: str):
    def controlla_ruolo(utente: UtenteDB = Depends(utente_corrente)) -> UtenteDB:
        if utente.ruolo != ruolo_ammesso:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Permessi insufficienti per questa operazione.")
        return utente

    return controlla_ruolo


richiedi_admin = richiedi_ruolo("admin")
richiedi_ente = richiedi_ruolo("ente")
richiedi_cittadino = richiedi_ruolo("cittadino")