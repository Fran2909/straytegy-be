
CREATE TABLE utenti (
    id SERIAL PRIMARY KEY,
    codice_fiscale VARCHAR(16) NOT NULL UNIQUE CHECK (codice_fiscale ~ '^([0-9]{11}|[A-Z0-9]{16})$')) --in futuro con hash per GDPR,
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