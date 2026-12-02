
CREATE TABLE utenti (
    id SERIAL PRIMARY KEY,
    codice_fiscale VARCHAR(16) NOT NULL UNIQUE CHECK (codice_fiscale ~ '^([0-9]{11}|[A-Z0-9]{16})$'),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    ruolo TEXT NOT NULL CHECK ((ruolo = 'cittadino' AND username IS NOT NULL)
                                OR (ruolo = 'ente' AND ragione_sociale IS NOT NULL)
                                OR ruolo = 'admin'
                        ),
    ragione_sociale TEXT,
    username TEXT UNIQUE,
    stato TEXT NOT NULL DEFAULT 'attivo' CHECK (stato IN ('attivo', 'sospeso'))
);

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE cani (
    id SERIAL PRIMARY KEY,
    codice_microchip VARCHAR(15) NOT NULL UNIQUE CHECK (codice_microchip ~ '^[0-9]{15}$'),
    stato_attuale TEXT NOT NULL DEFAULT 'censito' CHECK (stato_attuale IN ('censito', 'cane_quartiere', 'non_piu_randagio')),
    ultima_posizione GEOGRAPHY(Point, 4326) NOT NULL,
    descrizione TEXT NOT NULL,
    foto_url TEXT,
    note_sanitarie TEXT,
    data_inserimento NOT NULL TIMESTAMPTZ DEFAULT NOW(),
    id_ente INTEGER NOT NULL REFERENCES utenti(id)
);

CREATE INDEX idx_cani_ultima_posizione ON cani USING GIST (ultima_posizione);