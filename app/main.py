from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.rotte import admin, auth, cani, segnalazioni

app = FastAPI(title="Straytegy API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(cani.router)
app.include_router(segnalazioni.router)

@app.get("/")
def read_root() -> dict[str,str]:
    return {"status": "Straytegy Backend Active"}