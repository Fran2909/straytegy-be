from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.modelli.utente import UtenteDB
from app.schemi.cane import Cane, CaneAggiorna, CaneNuovo, StatoCane
from app.core.sicurezza import richiedi_ente
from app.servizi import cane_service


router = APIRouter(prefix="/cani", tags=["cani"])

@router.get("")
def elenco_cani(stato: StatoCane | None = None, lat: float | None = None, lon: float | None = None, raggio_metri: float | None = None, db: Session = Depends(get_db), _utente: UtenteDB = Depends(richiedi_ente)) -> list[Cane]:
    posizione_none = lat is None and lon is None and raggio_metri is None
    posizione_not_none = lat is not None and lon is not None and raggio_metri is not None

    if not (posizione_none or posizione_not_none):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Per la ricerca geografica devi specificare latitudine, longitudine e raggio insieme")
    return cane_service.lista_cani(db, stato=stato, lat=lat, lon=lon, raggio_metri=raggio_metri)

@router.get("/{cane_id}")
def dettaglio_cane(cane_id: int, db: Session = Depends(get_db), _ente: UtenteDB = Depends(richiedi_ente)) -> Cane:
    cane = cane_service.info_cane(db,cane_id)
    
    if cane is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cane non trovato")
    return cane

@router.post("", status_code=status.HTTP_201_CREATED)
def aggiungi_cane(dati: CaneNuovo, db: Session = Depends(get_db), ente: UtenteDB = Depends(richiedi_ente)) -> Cane:
    try:
        return cane_service.crea_cane(db, dati, ente_id=ente.id)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Codice microchip già registrato")

@router.patch("/{cane_id}")
def aggiorna_cane(cane_id: int, dati: CaneAggiorna, db: Session = Depends(get_db), ente: UtenteDB = Depends(richiedi_ente)) -> Cane:
    cane = cane_service.info_cane(db, cane_id)
    if cane is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cane non trovato")
    try:
        return cane_service.aggiorna_cane(db, cane, dati, ente_id=ente.id)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Codice microchip già registrato")