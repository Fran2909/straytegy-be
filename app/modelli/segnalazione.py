from datetime import datetime

from geoalchemy2 import Geography, WKBElement
from geoalchemy2.shape import to_shape
from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class SegnalazioneDB(Base):
    __tablename__ = "segnalazioni"

    id: Mapped[int] = mapped_column(primary_key=True)
    posizione: Mapped[WKBElement | None] = mapped_column(Geography(geometry_type="POINT", srid=4326))
    indirizzo_manuale: Mapped[str | None]
    taglia: Mapped[str]
    pelo: Mapped[str]
    colore: Mapped[str]
    descrizione_somatica: Mapped[str | None]
    livello_urgenza: Mapped[int]
    foto_url: Mapped[str | None]
    stato_lavorazione: Mapped[str] = mapped_column(server_default="nuova")
    riscontro_cittadino: Mapped[str | None]
    note_interne: Mapped[str | None]
    id_utente: Mapped[int] = mapped_column(ForeignKey("utenti.id"))
    id_cane: Mapped[int | None] = mapped_column(ForeignKey("cani.id", ondelete="SET NULL"))
    id_ente: Mapped[int | None] = mapped_column(ForeignKey("utenti.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    @property
    def lat(self) -> float | None:
        if self.posizione is None:
            return None
        return to_shape(self.posizione).y

    @property
    def lon(self) -> float | None:
        if self.posizione is None:
            return None
        return to_shape(self.posizione).x