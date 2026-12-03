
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
    data_inserimento TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    id_ente INTEGER NOT NULL REFERENCES utenti(id)
);

CREATE INDEX idx_cani_ultima_posizione ON cani USING GIST (ultima_posizione);

CREATE TABLE segnalazioni (
    id SERIAL PRIMARY KEY,
    posizione GEOGRAPHY(Point, 4326),
    indirizzo_manuale TEXT,
    taglia TEXT NOT NULL CHECK (taglia IN ('piccola', 'media', 'grande')),
    pelo TEXT NOT NULL CHECK (pelo IN ('corto', 'medio', 'lungo')),
    colore TEXT NOT NULL CHECK (length(btrim(colore)) > 0),
    descrizione_somatica TEXT,
    livello_urgenza SMALLINT NOT NULL CHECK (livello_urgenza BETWEEN 1 AND 5),
    foto_url TEXT,
    stato_lavorazione TEXT NOT NULL DEFAULT 'nuova' CHECK (stato_lavorazione IN ('nuova', 'in_corso', 'risolta', 'rifiutata')),
    riscontro_cittadino TEXT,
    note_interne TEXT,
    id_utente INTEGER NOT NULL REFERENCES utenti(id),
    id_cane INTEGER REFERENCES cani(id) ON DELETE SET NULL,
    id_ente INTEGER REFERENCES utenti(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (
        posizione IS NOT NULL
        OR (indirizzo_manuale IS NOT NULL AND length(btrim(indirizzo_manuale)) > 0)
    )
);

CREATE INDEX idx_segnalazioni_posizione ON segnalazioni USING GIST (posizione);