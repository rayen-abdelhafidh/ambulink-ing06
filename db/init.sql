-- Schéma + données 100 % fictives (plaques et positions inventées, région de Sfax)
CREATE TABLE IF NOT EXISTS ambulances (
    id          SERIAL PRIMARY KEY,
    plate       TEXT UNIQUE NOT NULL,
    status      TEXT NOT NULL DEFAULT 'disponible'
                CHECK (status IN ('disponible', 'en_mission', 'hors_service')),
    lat         DOUBLE PRECISION,
    lon         DOUBLE PRECISION,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_ambulances_status ON ambulances(status);

INSERT INTO ambulances (plate, status, lat, lon) VALUES
 ('DEMO-001', 'disponible',   34.7406, 10.7603),
 ('DEMO-002', 'en_mission',   34.7550, 10.7400),
 ('DEMO-003', 'disponible',   34.7200, 10.7300),
 ('DEMO-004', 'hors_service', 34.7700, 10.7800),
 ('DEMO-005', 'en_mission',   34.7350, 10.7900)
ON CONFLICT DO NOTHING;
