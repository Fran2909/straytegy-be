from fastapi import FastAPI

app = FastAPI(title="Straytegy API")

@app.get("/")
def read_root() -> dict[str,str]:
    return {"status": "Straytegy Backend Active"}