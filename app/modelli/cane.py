from datetime import datetime
from geoalchemy2 import Geography, WKBElement
from geoalchemy2.shape import to_shape
from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class CaneDB(Base):
    __tablename__ = "cani"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    codice_microchip: Mapped[str] = mapped_column(unique=True)
    stato_attuale: Mapped[str] = mapped_column(server_default="censito")
    ultima_posizione: Mapped[WKBElement] = mapped_column(Geography(geometry_type="POINT", srid=4326))
    descrizione: Mapped[str]
    foto_url: Mapped[str | None]
    note_sanitarie: Mapped[str | None]
    data_inserimento: Mapped[datetime] = mapped_column(server_default=func.now())
    id_ente: Mapped[int] = mapped_column(ForeignKey("utenti.id"))

    @property
    def lat(self) -> float:
        return to_shape(self.ultima_posizione).y

    @property
    def lon(self) -> float:
        return to_shape(self.ultima_posizione).x