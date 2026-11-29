
CREATE TABLE utenti (
    id SERIAL PRIMARY KEY,
    codice_fiscale VARCHAR(16) NOT NULL UNIQUE CHECK (char_length(codice_fiscale) IN (11, 16)),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    ruolo TEXT NOT NULL CHECK (ruolo IN ('admin', 'ente', 'cittadino')),
    ragione_sociale TEXT,
    username TEXT,
    stato TEXT NOT NULL DEFAULT 'attivo' CHECK (stato IN ('attivo', 'sospeso'))
);