from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_read_root():
    risposta = client.get("/")
    assert risposta.status_code == 200
    assert risposta.json() == {"status":"Straytegy Backend Active"}