
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Ruolo = Literal["admin", "ente", "cittadino"]
Stato = Literal["attivo", "sospeso"]

class CittadinoNuovo(BaseModel):
    codice_fiscale: str = Field(min_length=16, max_length=16)
    email: EmailStr
    password: str = Field(min_length=8)
    username: str = Field(min_length=3, max_length=50)

class EnteNuovo(BaseModel):
    codice_fiscale: str = Field(min_length=11, max_length=16)
    email: EmailStr
    password: str = Field(min_length=8)
    ragione_sociale: str = Field(min_length=2, max_length=50)

class UtenteStatoAggiorna(BaseModel):
    stato: Stato

class Utente(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    ruolo: Ruolo
    ragione_sociale: str | None = None
    username: str | None = None
    stato: Stato

class UtenteAdminRisposta(Utente):
    codice_fiscale: str