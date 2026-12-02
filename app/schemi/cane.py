from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator, ConfigDict

StatoCane = Literal["censito","cane_quartiere","non_piu_randagio"]

class CaneNuovo(BaseModel):
    codice_microchip: str | None = Field(pattern=r"^[0-9]{15}$")
    stato_attuale: StatoCane | None = None
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    descrizione: str = Field(min_length=3, max_length=1000)
    foto_url: str | None = None
    note_sanitarie: str | None = None
    

class CaneAggiorna(BaseModel):
    codice_microchip: str | None = Field(pattern=r"^[0-9]{15}$")
    stato_attuale: StatoCane | None
    lat: float | None = Field(ge=-90, le=90)
    lon: float | None = Field(ge=-180, le=180)
    descrizione: str | None = Field(min_length=3, max_length=1000)
    foto_url: str | None = None
    note_sanitarie: str | None = None
    
    @model_validator(mode="after")
    def controlla_campi_patch(self):
        if (self.lat is None) != (self.lon is None):
            raise ValueError("Per aggiornare la posizione servono sia lat sia lon.")
        for campo in ("codice_microchip", "stato_attuale", "descrizione"):
            if campo in self.model_fields_set and getattr(self, campo) is None:
                raise ValueError(f"Il campo '{campo}' non può essere null.")
        return self
    
class Cane(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    codice_microchip: str 
    stato_attuale: StatoCane
    lat: float 
    lon: float 
    descrizione: str 
    foto_url: str | None = None
    note_sanitarie: str | None = None
    data_inserimento: datetime
    id_ente: int