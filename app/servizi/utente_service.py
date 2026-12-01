from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.sicurezza import calcola_hash
from app.db.database import get_db
from app.modelli.utente import UtenteDB
from app.schemi.utente import CittadinoNuovo, EnteNuovo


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
