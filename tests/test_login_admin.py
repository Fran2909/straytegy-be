import jwt
from sqlalchemy.orm import Session

from app.core.config import JWT_SECRET
from app.core.sicurezza import calcola_hash
from app.db.database import engine
from app.modelli.utente import UtenteDB


def _crea_utente_db(
    *,
    email: str,
    cf: str,
    ruolo: str,
    username: str | None = None,
    ragione_sociale: str | None = None,
    stato: str = "attivo",
) -> int:
    with Session(engine) as db:
        u = UtenteDB(
            codice_fiscale=cf,
            email=email,
            password_hash=calcola_hash("password123"),
            ruolo=ruolo,
            username=username,
            ragione_sociale=ragione_sociale,
            stato=stato,
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        return u.id


def _fai_login(client, email: str) -> str:
    res = client.post("/auth/login", json={"email": email, "password": "password123"})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_login_e_me_ok(client):
    _crea_utente_db(
        email="mario@test.it",
        cf="RSSMRA80A01H501U",
        ruolo="cittadino",
        username="mariorossi",
    )
    res_login = client.post(
        "/auth/login",
        json={"email": "  Mario@Test.IT ", "password": "password123"},
    )
    assert res_login.status_code == 200
    token = res_login.json()["access_token"]

    res_me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res_me.status_code == 200
    assert res_me.json()["email"] == "mario@test.it"


def test_login_credenziali_errate_401(client):
    _crea_utente_db(
        email="mario@test.it",
        cf="RSSMRA80A01H501U",
        ruolo="cittadino",
        username="mariorossi",
    )
    res = client.post(
        "/auth/login",
        json={"email": "mario@test.it", "password": "sbagliata"},
    )
    assert res.status_code == 401
    assert res.json()["detail"] == "Email o password sbagliati"


def test_login_password_troppo_lunga_422(client):
    res = client.post(
        "/auth/login",
        json={"email": "mario@test.it", "password": "a" * 129},
    )
    assert res.status_code == 422


def test_me_token_senza_sub_o_sub_non_numero_401(client):
    token_senza_sub = jwt.encode({"exp": 9999999999}, JWT_SECRET, algorithm="HS256")
    assert (
        client.get("/auth/me", headers={"Authorization": f"Bearer {token_senza_sub}"}).status_code
        == 401
    )

    token_sub_testo = jwt.encode(
        {"sub": "abc", "exp": 9999999999}, JWT_SECRET, algorithm="HS256"
    )
    assert (
        client.get("/auth/me", headers={"Authorization": f"Bearer {token_sub_testo}"}).status_code
        == 401
    )


def test_permessi_admin_cittadino_403_admin_200_e_auto_sospensione_400(client):
    cittadino_id = _crea_utente_db(
        email="mario@test.it",
        cf="RSSMRA80A01H501U",
        ruolo="cittadino",
        username="mariorossi",
    )
    admin_id = _crea_utente_db(
        email="admin@test.it",
        cf="ADMINT80A01H501U",
        ruolo="admin",
        username="superadmin",
    )

    token_cittadino = _fai_login(client, "mario@test.it")
    token_admin = _fai_login(client, "admin@test.it")
    headers_citt = {"Authorization": f"Bearer {token_cittadino}"}
    headers_admin = {"Authorization": f"Bearer {token_admin}"}

    assert client.get("/admin/utenti", headers=headers_citt).status_code == 403
    assert (
        client.patch(
            f"/admin/utenti/{cittadino_id}/stato",
            headers=headers_citt,
            json={"stato": "sospeso"},
        ).status_code
        == 403
    )

    res_lista = client.get("/admin/utenti", headers=headers_admin)
    assert res_lista.status_code == 200
    assert len(res_lista.json()) == 2

    res_ente = client.post(
        "/admin/enti",  
        headers=headers_admin,
        json={
            "codice_fiscale": "12345678901",
            "email": "canile@test.it",
            "password": "password123",
            "ragione_sociale": "Canile Comunale",
        },
    )
    assert res_ente.status_code == 201

    res_ente_422 = client.post(
        "/admin/enti", 
        headers=headers_admin,
        json={
            "codice_fiscale": 123,
            "email": "canile2@test.it",
            "password": "password123",
            "ragione_sociale": "Canile Due",
        },
    )
    assert res_ente_422.status_code == 422

    res_sosp = client.patch(
        f"/admin/utenti/{cittadino_id}/stato",
        headers=headers_admin,
        json={"stato": "sospeso"},
    )
    assert res_sosp.status_code == 200
    assert res_sosp.json()["stato"] == "sospeso"

    res_self = client.patch(
        f"/admin/utenti/{admin_id}/stato",
        headers=headers_admin,
        json={"stato": "sospeso"},
    )
    assert res_self.status_code == 400