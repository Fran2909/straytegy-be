from sqlalchemy.orm import Session

from app.core.sicurezza import calcola_hash
from app.db.database import engine
from app.modelli.utente import UtenteDB


def _crea_e_logga(
    client,
    *,
    email: str,
    cf: str,
    ruolo: str,
    username: str | None = None,
    ragione_sociale: str | None = None,
) -> tuple[int, dict[str, str]]:
    with Session(engine) as db:
        u = UtenteDB(
            codice_fiscale=cf,
            email=email,
            password_hash=calcola_hash("password123"),
            ruolo=ruolo,
            username=username,
            ragione_sociale=ragione_sociale,
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        utente_id = u.id

    res = client.post("/auth/login", json={"email": email, "password": "password123"})
    token = res.json()["access_token"]
    return utente_id, {"Authorization": f"Bearer {token}"}


def test_invio_segnalazione_gps_e_indirizzo_manuale(client):
    _, headers_citt = _crea_e_logga(
        client,
        email="mario@test.it",
        cf="RSSMRA80A01H501U",
        ruolo="cittadino",
        username="mariorossi",
    )

    # 1. Segnalazione con GPS -> 201
    r1 = client.post(
        "/segnalazioni",
        headers=headers_citt,
        json={
            "lat": 45.4642,
            "lon": 9.1900,
            "taglia": "media",
            "pelo": "corto",
            "colore": "marrone",
            "descrizione_somatica": "Collare rosso",
            "livello_urgenza": 4,
        },
    )
    assert r1.status_code == 201
    d1 = r1.json()
    assert d1["stato_lavorazione"] == "nuova"
    assert "note_interne" not in d1
    assert "id_cane" not in d1

    # 2. Segnalazione solo con indirizzo manuale (senza GPS) -> 201
    r2 = client.post(
        "/segnalazioni",
        headers=headers_citt,
        json={
            "indirizzo_manuale": "Via Roma 10, Milano",
            "taglia": "piccola",
            "pelo": "lungo",
            "colore": "bianco",
            "livello_urgenza": 2,
        },
    )
    assert r2.status_code == 201
    assert r2.json()["lat"] is None
    assert r2.json()["indirizzo_manuale"] == "Via Roma 10, Milano"

    # 3. Senza GPS e senza indirizzo -> 422
    r_err = client.post(
        "/segnalazioni",
        headers=headers_citt,
        json={
            "taglia": "grande",
            "pelo": "medio",
            "colore": "nero",
            "livello_urgenza": 5,
        },
    )
    assert r_err.status_code == 422


def test_flusso_completo_cittadino_ente_e_contatori_generali(client):
    _, headers_citt1 = _crea_e_logga(
        client,
        email="mario@test.it",
        cf="RSSMRA80A01H501U",
        ruolo="cittadino",
        username="mariorossi",
    )
    _, headers_citt2 = _crea_e_logga(
        client,
        email="anna@test.it",
        cf="BNCNNA85B41H501Y",
        ruolo="cittadino",
        username="annabianchi",
    )
    ente_id, headers_ente = _crea_e_logga(
        client,
        email="asl@test.it",
        cf="12345678901",
        ruolo="ente",
        ragione_sociale="ASL Veterinaria",
    )
    _, headers_admin = _crea_e_logga(
        client,
        email="admin@test.it",
        cf="ADMINT80A01H501U",
        ruolo="admin",
        username="superadmin",
    )

    # Ente crea un cane censito
    cane_id = client.post(
        "/cani",
        headers=headers_ente,
        json={
            "codice_microchip": "380260000123456",
            "lat": 45.4642,
            "lon": 9.1900,
            "descrizione": "Cane di quartiere zona centro",
            "stato_attuale": "cane_quartiere",
        },
    ).json()["id"]

    # Cittadino 1 invia segnalazione
    seg_id = client.post(
        "/segnalazioni",
        headers=headers_citt1,
        json={
            "lat": 45.4643,
            "lon": 9.1901,
            "taglia": "media",
            "pelo": "corto",
            "colore": "fulvo",
            "livello_urgenza": 3,
        },
    ).json()["id"]

    # Cittadino 1 NON può vedere dashboard enti né processare -> 403
    assert client.get("/segnalazioni", headers=headers_citt1).status_code == 403
    assert (
        client.patch(
            f"/segnalazioni/{seg_id}",
            headers=headers_citt1,
            json={"stato_lavorazione": "risolta"},
        ).status_code
        == 403
    )

    # Cittadino 2 in /mie NON vede segnalazione di Cittadino 1
    assert client.get("/segnalazioni/mie", headers=headers_citt2).json() == []

    # Contatori generali pubblici prima della chiusura: 1 totale, 0 chiuse
    gen1 = client.get("/segnalazioni/generali")
    assert gen1.status_code == 200
    assert gen1.json() == {"totale_segnalazioni": 1, "segnalazioni_chiuse": 0}

    # Ente con id_cane inesistente -> 404
    assert (
        client.patch(
            f"/segnalazioni/{seg_id}",
            headers=headers_ente,
            json={"id_cane": 9999},
        ).status_code
        == 404
    )

    # Ente processa la segnalazione, collega il cane e scrive riscontro + note interne
    upd = client.patch(
        f"/segnalazioni/{seg_id}",
        headers=headers_ente,
        json={
            "stato_lavorazione": "risolta",
            "id_cane": cane_id,
            "riscontro_cittadino": "Era un cane di quartiere già sterilizzato e controllato.",
            "note_interne": "Verificato microchip da pattuglia mattina.",
        },
    )
    assert upd.status_code == 200
    assert upd.json()["id_ente"] == ente_id
    assert upd.json()["id_cane"] == cane_id

    # Admin supervisiona (200 in GET) ma NON può processare (403 in PATCH)
    res_admin = client.get("/segnalazioni", headers=headers_admin)
    assert res_admin.status_code == 200
    assert len(res_admin.json()) == 1
    assert (
        client.patch(
            f"/segnalazioni/{seg_id}",
            headers=headers_admin,
            json={"stato_lavorazione": "rifiutata"},
        ).status_code
        == 403
    )

    # Cittadino 1 vede stato ed esito in /mie, ma MAI note_interne né id_cane
    mie = client.get("/segnalazioni/mie", headers=headers_citt1).json()
    assert len(mie) == 1
    assert mie[0]["stato_lavorazione"] == "risolta"
    assert mie[0]["riscontro_cittadino"] == "Era un cane di quartiere già sterilizzato e controllato."
    assert "note_interne" not in mie[0]
    assert "id_cane" not in mie[0]

    # Contatori generali pubblici dopo la chiusura: 1 totale, 1 chiusa
    gen2 = client.get("/segnalazioni/generali").json()
    assert gen2 == {"totale_segnalazioni": 1, "segnalazioni_chiuse": 1}