from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Taglia = Literal["piccola", "media", "grande"]
Pelo = Literal["corto", "medio", "lungo"]
StatoSegnalazione = Literal["nuova", "in_corso", "risolta", "rifiutata"]


class SegnalazioneNuova(BaseModel):
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    indirizzo_manuale: str | None = Field(default=None, min_length=3, max_length=255)
    taglia: Taglia
    pelo: Pelo
    colore: str = Field(min_length=2, max_length=50)
    descrizione_somatica: str | None = Field(default=None, max_length=1000)
    livello_urgenza: int = Field(ge=1, le=5)
    foto_url: str | None = Field(default=None, max_length=500)

    @field_validator("indirizzo_manuale", "colore", "descrizione_somatica", mode="before")
    @classmethod
    def pulisci_testi(cls, valore: object) -> object:
        return valore.strip() if isinstance(valore, str) else valore

    @model_validator(mode="after")
    def controlla_posizione(self):
        if (self.lat is None) != (self.lon is None):
            raise ValueError("Se usi il GPS devi inviare sia lat sia lon.")
        if self.lat is None and self.indirizzo_manuale is None:
            raise ValueError("Devi indicare le coordinate GPS (lat, lon) oppure un indirizzo manuale.")
        return self


class SegnalazioneAggiorna(BaseModel):
    stato_lavorazione: StatoSegnalazione | None = None
    id_cane: int | None = Field(default=None, ge=1)
    riscontro_cittadino: str | None = Field(default=None, max_length=500)
    note_interne: str | None = Field(default=None, max_length=1000)

    @field_validator("riscontro_cittadino", "note_interne", mode="before")
    @classmethod
    def pulisci_testi(cls, valore: object) -> object:
        return valore.strip() if isinstance(valore, str) else valore

    @model_validator(mode="after")
    def controlla_stato_non_null(self):
        if "stato_lavorazione" in self.model_fields_set and self.stato_lavorazione is None:
            raise ValueError("Il campo 'stato_lavorazione' non può essere null.")
        return self


class SegnalazioneCittadino(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lat: float | None
    lon: float | None
    indirizzo_manuale: str | None
    taglia: Taglia
    pelo: Pelo
    colore: str
    descrizione_somatica: str | None
    livello_urgenza: int
    foto_url: str | None
    stato_lavorazione: StatoSegnalazione
    riscontro_cittadino: str | None
    created_at: datetime


class SegnalazioneEnte(SegnalazioneCittadino):
    id_utente: int
    id_cane: int | None
    id_ente: int | None
    note_interne: str | None


class SegnalazioniGenerali(BaseModel):
    totale_segnalazioni: int
    segnalazioni_chiuse: int