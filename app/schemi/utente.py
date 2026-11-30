
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Ruolo = Literal["admin", "ente", "cittadino"]
Stato = Literal["attivo", "sospeso"]

class CittadinoNuovo(BaseModel):
    codice_fiscale: str = Field(pattern=r"^[A-Z0-9]{16}$")
    email: EmailStr
    password: str = Field(min_length=8)
    username: str = Field(min_length=3, max_length=50)
    
    @field_validator("codice_fiscale", mode="before")
    @classmethod
    def cf_in_maiuscolo(cls, valore: str):
        return valore.strip().upper()
    
    @field_validator("email", mode="before")
    @classmethod
    def email_in_minuscolo(cls, valore:str):
        return valore.strip().lower()

class EnteNuovo(BaseModel):
    codice_fiscale: str = Field(pattern=r"^[0-9]{11}|[A-Z0-9]{16}$")
    email: EmailStr
    password: str = Field(min_length=8)
    ragione_sociale: str = Field(min_length=2, max_length=50)
    
    @field_validator("codice_fiscale", mode="before")
    @classmethod
    def cf_in_maiuscolo(cls, valore: str):
        return valore.strip().upper()
    
    @field_validator("email", mode="before")
    @classmethod
    def email_in_minuscolo(cls, valore:str):
        return valore.strip().lower()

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