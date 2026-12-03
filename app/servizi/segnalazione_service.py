from geoalchemy2 import WKTElement
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modelli.segnalazione import SegnalazioneDB
from app.schemi.segnalazione import SegnalazioneAggiorna, SegnalazioneNuova


def _punto_postgis(lat: float | None, lon: float | None) -> WKTElement | None:
    if lat is None or lon is None:
        return None
    return WKTElement(f"POINT({lon} {lat})", srid=4326)


def crea_segnalazione(db: Session, dati: SegnalazioneNuova, utente_id: int) -> SegnalazioneDB:
    
    nuova = SegnalazioneDB(
        posizione=_punto_postgis(dati.lat, dati.lon),
        indirizzo_manuale=dati.indirizzo_manuale,
        taglia=dati.taglia,
        pelo=dati.pelo,
        colore=dati.colore,
        descrizione_somatica=dati.descrizione_somatica,
        livello_urgenza=dati.livello_urgenza,
        foto_url=dati.foto_url,
        id_utente=utente_id,
    )
    db.add(nuova)
    db.commit()
    db.refresh(nuova)
    return nuova


def statistiche_generali(db: Session) -> dict[str, int]:
    totale = db.scalar(select(func.count(SegnalazioneDB.id))) or 0
    chiuse = (db.scalar(select(func.count(SegnalazioneDB.id)).where(SegnalazioneDB.stato_lavorazione.in_(["risolta", "rifiutata"]))) or 0)
    return {
        "totale_segnalazioni": totale,
        "segnalazioni_chiuse": chiuse,
    }


def lista_segnalazioni_cittadino(db: Session, utente_id: int) -> list[SegnalazioneDB]:
    return list(db.scalars(select(SegnalazioneDB).where(SegnalazioneDB.id_utente == utente_id).order_by(SegnalazioneDB.created_at.desc(), SegnalazioneDB.id.desc())).all())


def lista_segnalazioni_ente(db: Session, *, stato: str | None = None, urgenza_min: int | None = None, lat: float | None = None, lon: float | None = None, raggio_metri: float | None = None, ) -> list[SegnalazioneDB]:
    segnalazioni = select(SegnalazioneDB).order_by(SegnalazioneDB.livello_urgenza.desc(), SegnalazioneDB.created_at.desc(), SegnalazioneDB.id.desc())
    if stato is not None:
        segnalazioni = segnalazioni.where(SegnalazioneDB.stato_lavorazione == stato)
    if urgenza_min is not None:
        segnalazioni = segnalazioni.where(SegnalazioneDB.livello_urgenza >= urgenza_min)
    if lat is not None and lon is not None and raggio_metri is not None:
        punto_ricerca = func.ST_GeogFromText(f"SRID=4326;POINT({lon} {lat})")
        segnalazioni = segnalazioni.where(func.ST_DWithin(SegnalazioneDB.posizione, punto_ricerca, raggio_metri))
    return list(db.scalars(segnalazioni).all())


def info_segnalazione(db: Session, segnalazione_id: int)-> SegnalazioneDB | None:
    return db.get(SegnalazioneDB, segnalazione_id)


def aggiorna_segnalazione(db: Session, segnalazione: SegnalazioneDB, dati: SegnalazioneAggiorna, ente_id: int, ) -> SegnalazioneDB:
    campi = dati.model_dump(exclude_unset=True)
    for chiave, valore in campi.items():
        setattr(segnalazione, chiave, valore)

    segnalazione.id_ente = ente_id
    db.commit()
    db.refresh(segnalazione)
    return segnalazione