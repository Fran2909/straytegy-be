from geoalchemy2 import WKTElement
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modelli.cane import CaneDB
from app.schemi.cane import CaneNuovo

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
    