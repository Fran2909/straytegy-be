# Straytegy (Backend)

API per la segnalazione e il monitoraggio dei cani randagi / di quartiere.

## Avvio in locale

1. Crea e attiva il venv: `python3 -m venv .venv && source .venv/bin/activate`
2. Installa le dipendenze: `pip install -r requirements.txt`
3. Configura l'ambiente: `cp .env.example .env` (poi imposta il tuo `DATABASE_URL`)
4. Crea il database e le tabelle (comanda `schema.sql`):
   `createdb straytegy`
   `psql straytegy -f app/db/schema.sql`
5. Avvia il server: `fastapi dev app/main.py`
6. Lancia i test: `pytest`
