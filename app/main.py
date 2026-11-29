from fastapi import FastAPI
from app.rotte import auth

app = FastAPI(title="Straytegy API")
app.include_router(auth.router)

@app.get("/")
def read_root() -> dict[str,str]:
    return {"status": "Straytegy Backend Active"}