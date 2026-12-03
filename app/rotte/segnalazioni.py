from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.sicurezza import richiedi_cittadino, richiedi_ente

from app.modelli.utente import UtenteDB
from app.schemi.segnalazione import (
    SegnalazioneAggiorna,
    SegnalazioneCittadino,
    SegnalazioneEnte,
    SegnalazioneNuova,
    SegnalazioniGenerali,
    StatoSegnalazione,
)
from app.servizi import cane_service, segnalazione_service

router = APIRouter(prefix="/segnalazioni", tags=["segnalazioni"])


@router.get("/generali")
def statistiche_pubbliche(db: Session = Depends(get_db)) -> SegnalazioniGenerali:
    return segnalazione_service.statistiche_generali(db)


@router.get("/mie")
def le_mie_segnalazioni(db: Session = Depends(get_db), cittadino: UtenteDB = Depends(richiedi_cittadino))-> list[SegnalazioneCittadino]:
    return segnalazione_service.lista_segnalazioni_cittadino(db, cittadino.id)


@router.post("", status_code=status.HTTP_201_CREATED)
def invia_segnalazione(dati: SegnalazioneNuova, db: Session = Depends(get_db), cittadino: UtenteDB = Depends(richiedi_cittadino)) -> SegnalazioneCittadino:
    return segnalazione_service.crea_segnalazione(db, dati, utente_id=cittadino.id)


@router.get("")
def elenco_segnalazioni_dashboard(
    stato: StatoSegnalazione | None = None,
    urgenza_min: int | None = Query(default=None, ge=1, le=5),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    raggio_metri: float | None = Query(default=None, gt=0, le=50_000),
    db: Session = Depends(get_db),
    _utente: UtenteDB = Depends(richiedi_ente),
) -> list[SegnalazioneEnte]:
    tutti_assenti = lat is None and lon is None and raggio_metri is None
    tutti_presenti = lat is not None and lon is not None and raggio_metri is not None
    if not (tutti_assenti or tutti_presenti):
        raise HTTPException(status_code=422, detail="Per la ricerca geografica devi specificare lat, lon e raggio insieme")

    return segnalazione_service.lista_segnalazioni_ente(db, stato=stato, urgenza_min=urgenza_min, lat=lat, lon=lon, raggio_metri=raggio_metri)


@router.get("/{segnalazione_id}")
def dettaglio_segnalazione(segnalazione_id: int, db: Session = Depends(get_db), _utente: UtenteDB = Depends(richiedi_ente))-> SegnalazioneEnte:
    segnalazione = segnalazione_service.info_segnalazione(db, segnalazione_id)
    if segnalazione is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Segnalazione non trovata")
    return segnalazione


@router.patch("/{segnalazione_id}")
def processa_segnalazione(segnalazione_id: int, dati: SegnalazioneAggiorna, db: Session = Depends(get_db), ente: UtenteDB = Depends(richiedi_ente)) -> SegnalazioneEnte:
    segnalazione = segnalazione_service.info_segnalazione(db, segnalazione_id)
    if segnalazione is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Segnalazione non trovata")

    if dati.id_cane is not None and cane_service.info_cane(db, dati.id_cane) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cane da collegare non trovato.")

    return segnalazione_service.aggiorna_segnalazione(db, segnalazione, dati, ente_id=ente.id)