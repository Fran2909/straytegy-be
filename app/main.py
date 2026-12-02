from fastapi import FastAPI
from app.rotte import admin, auth, cani, segnalazioni

app = FastAPI(title="Straytegy API")
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(cani.router)
app.include_router(segnalazioni.router)

@app.get("/")
def read_root() -> dict[str,str]:
    return {"status": "Straytegy Backend Active"}