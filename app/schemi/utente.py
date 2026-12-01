
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Ruolo = Literal["admin", "ente", "cittadino"]
Stato = Literal["attivo", "sospeso"]

class _UtenteNuovoBase(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    
    @field_validator("codice_fiscale", mode="before", check_fields=False)
    @classmethod
    def cf_in_maiuscolo(cls, valore: object) -> object:
        return valore.strip().upper() if isinstance(valore, str) else valore
    
    @field_validator("email", mode="before")
    @classmethod
    def email_in_minuscolo(cls, valore: object) -> object:
        return valore.strip().lower() if isinstance(valore, str) else valore

class CittadinoNuovo(_UtenteNuovoBase):
    codice_fiscale: str = Field(pattern=r"^[A-Z0-9]{16}$")
    username: str = Field(min_length=3, max_length=50)
    
class EnteNuovo(_UtenteNuovoBase):
    codice_fiscale: str = Field(pattern=r"^([0-9]{11}|[A-Z0-9]{16})$")
    ragione_sociale: str = Field(min_length=2, max_length=150)
    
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

class LoginRichiesta(BaseModel):
    email: EmailStr
    password: str
    
    @field_validator("email", mode="before")
    @classmethod
    def email_in_minuscolo(cls, valore: object) -> object:
        return valore.strip().lower() if isinstance(valore, str) else valore

    
class TokenRisposta(BaseModel):
    access_token: str
    token_type: str = "bearer"