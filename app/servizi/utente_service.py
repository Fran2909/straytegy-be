from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.sicurezza import calcola_hash, crea_token_accesso, password_giusta
from app.modelli.utente import UtenteDB
from app.schemi.utente import CittadinoNuovo, EnteNuovo, LoginRichiesta, TokenRisposta


def _crea_utente( db: Session, *, codice_fiscale: str, email:str, password: str, ruolo: str, username: str | None = None, ragione_sociale: str | None = None) -> UtenteDB:
    nuovo_utente = UtenteDB(codice_fiscale=codice_fiscale,
                            email=email,
                            password_hash=calcola_hash(password),
                            ruolo=ruolo,
                            username=username,
                            ragione_sociale=ragione_sociale)
    
    db.add(nuovo_utente)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(nuovo_utente)
    return nuovo_utente

def crea_cittadino(dati: CittadinoNuovo, db: Session) -> UtenteDB:
    return _crea_utente(
        db,
        codice_fiscale=dati.codice_fiscale,
        email=dati.email,
        password=dati.password,
        ruolo="cittadino",
        username=dati.username,
    )

def crea_ente(dati: EnteNuovo, db: Session) -> UtenteDB:
    return _crea_utente(db,
                        codice_fiscale=dati.codice_fiscale,
                        email=dati.email,
                        password=dati.password,
                        ruolo="ente",
                        ragione_sociale=dati.ragione_sociale,
                        )


def autentica_utente(dati: LoginRichiesta, db: Session) -> UtenteDB:
    utente = db.scalar(select(UtenteDB).where(UtenteDB.username == dati.username))
    if utente is None or not password_giusta(dati.password, utente.password_hash):
        return None
    return utente

def lista_utenti(db: Session, ruolo: str | None = None, stato: str | None = None) -> list[UtenteDB]:
    utenti = select(UtenteDB).order_by(UtenteDB.id)
    if ruolo is not None:
        utenti = utenti.where(UtenteDB.ruolo == ruolo)
    if stato is not None:
        utenti = utenti.where(UtenteDB.stato == stato)
    return list(db.scalars(utenti).all())


def aggiorna_stato_utente(db: Session, utente_id: int, nuovo_stato: str) -> UtenteDB | None:
    utente = db.get(UtenteDB, utente_id)
    if utente is None:
        return None
    utente.stato = nuovo_stato
    db.commit()
    db.refresh(utente)
    return utente