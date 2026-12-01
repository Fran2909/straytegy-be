
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.modelli.utente import UtenteDB
from app.schemi.utente import EnteNuovo, Ruolo, Stato, Utente, UtenteAdminRisposta, UtenteStatoAggiorna
from app.db.database import get_db
from app.servizi import utente_service
from app.core.sicurezza import richiedi_admin

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/ente", status_code=status.HTTP_201_CREATED)
def registra_ente(dati: EnteNuovo, db: Session = Depends(get_db), _admin: UtenteDB = Depends(richiedi_admin)) -> Utente:
    try:
        return utente_service.crea_ente(dati,db)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email o codice fiscale già presente.")

@router.get("/utenti")
def elenco_utenti(ruolo: Ruolo | None = None, stato: Stato | None = None, db: Session = Depends(get_db), _admin: UtenteDB = Depends(richiedi_admin)) -> list[UtenteAdminRisposta]:
    return utente_service.lista_utenti(db, ruolo, stato)


@router.patch("/utenti/{utente_id}/stato")
def cambia_stato_utente(utente_id: int, dati: UtenteStatoAggiorna, db: Session = Depends(get_db), admin_corrente: UtenteDB = Depends(richiedi_admin)) -> UtenteAdminRisposta:
    if utente_id == admin_corrente.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Non puoi modificare lo stato del tuo stesso account.")
    utente = utente_service.aggiorna_stato_utente(db, utente_id, dati.stato)
    if utente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utente non trovato.")
    return utente
