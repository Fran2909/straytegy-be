from geoalchemy2 import WKTElement
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modelli.cane import CaneDB
from app.schemi.cane import CaneAggiorna, CaneNuovo

def _punto_postgis(lat: float, lon: float) -> WKTElement:
    return WKTElement(f"POINT({lon} {lat})", srid=4326)
        
def crea_cane(dati: CaneNuovo, db: Session, ente_id: int) -> CaneDB:
    

    nuovo_cane = CaneDB(
        codice_microchip=dati.codice_microchip,
        stato_attuale=dati.stato_attuale,
        ultima_posizione=_punto_postgis(dati.lat,dati.lon),
        descrizione=dati.descrizione,
        foto_url=dati.foto_url,
        note_sanitarie=dati.note_sanitarie,
        id_ente=ente_id
    )
    
    db.add(nuovo_cane)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(nuovo_cane)
    return nuovo_cane

def lista_cani(db: Session, *, stato: str | None = None, lat: float | None = None, lon: float | None = None, raggio_metri: float | None = None) -> list[CaneDB]:
    cani = select(CaneDB).order_by(CaneDB.id)   
    
    if stato is not None:
        cani = cani.where(CaneDB.stato_attuale == stato)
    if lat is not None and lon is not None and raggio_metri is not None:
        punto = func.ST_GeogFromText(f"SRID=4326;POINT({lon} {lat})") 
        cani = cani.where(func.ST_DWithin(CaneDB.ultima_posizione, punto, raggio_metri))
    return list(db.scalars(cani).all())

def info_cane(id: int, db: Session) -> CaneDB | None:
    return db.get(CaneDB, id)

def aggiorna_cane(cane: CaneDB, dati: CaneAggiorna, ente_id: int, db: Session)-> CaneDB:
    # Estrae solo i campi davvero inviati nel JSON, ignorando quelli omessi (PATCH)
    campi = dati.model_dump(exclude_unset=True)

    # Rimuove lat/lon perché in CaneDB sono @property di sola lettura, non colonne
    lat = campi.pop("lat", None)
    lon = campi.pop("lon", None)
    if lat is not None and lon is not None:
        cane.ultima_posizione = _punto_postgis(lat, lon)

    # Aggiorna dinamicamente i campi rimasti (sicuro perché già filtrati da Pydantic)
    for chiave, valore in campi.items():
        setattr(cane, chiave, valore)

    # Registra sempre l'ente che ha effettuato l'ultima modifica (dal token JWT)
    cane.id_ente = ente_id

    try:
        db.commit()
    except IntegrityError:
        # Ripristina la sessione se il nuovo microchip viola il vincolo UNIQUE
        db.rollback()
        raise
    db.refresh(cane)
    return cane