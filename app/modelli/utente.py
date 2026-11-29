from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base

class UtenteDB(Base):
    __tablename__ = "utenti"
    
    id: Mapped[int] = mapped_column(primary_key=True)  
    codice_fiscale: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    ruolo: Mapped[str]
    ragione_sociale: Mapped[str | None]
    username: Mapped[str | None]
    stato: Mapped[str] = mapped_column(server_default="attivo")