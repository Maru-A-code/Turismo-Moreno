-- data/sql/01_schema.sql
-- Esquema relacional para Turismo Moreno - Planificador por Presupuesto

BEGIN;

DROP TABLE IF EXISTS simulation_runs CASCADE;
DROP TABLE IF EXISTS places CASCADE;
DROP TABLE IF EXISTS zone_distances CASCADE;
DROP TABLE IF EXISTS zones CASCADE;

CREATE TABLE zones (
    zone_id SERIAL PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE zone_distances (
    distance_id SERIAL PRIMARY KEY,
    origin_zone_id INTEGER NOT NULL REFERENCES zones(zone_id) ON DELETE CASCADE,
    destination_zone_id INTEGER NOT NULL REFERENCES zones(zone_id) ON DELETE CASCADE,
    distance_km NUMERIC(5, 2) NOT NULL CHECK (distance_km > 0),
    CONSTRAINT uq_zone_pair UNIQUE (origin_zone_id, destination_zone_id)
);

CREATE TABLE places (
    place_id VARCHAR(80) PRIMARY KEY,
    name VARCHAR(140) NOT NULL,
    zone_id INTEGER NOT NULL REFERENCES zones(zone_id) ON DELETE RESTRICT,
    category VARCHAR(20) NOT NULL CHECK (category IN ('plaza', 'museo', 'comida')),
    price_per_person INTEGER NOT NULL DEFAULT 0 CHECK (price_per_person >= 0),
    description TEXT NOT NULL,
    buses VARCHAR(160),
    maps_url TEXT,
    photo_key VARCHAR(80),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE simulation_runs (
    run_id BIGSERIAL PRIMARY KEY,
    budget_ars INTEGER NOT NULL CHECK (budget_ars > 0),
    people_count INTEGER NOT NULL CHECK (people_count >= 1),
    origin_zone_id INTEGER NOT NULL REFERENCES zones(zone_id) ON DELETE RESTRICT,
    transport_mode VARCHAR(20) NOT NULL CHECK (transport_mode IN ('colectivo', 'uber', 'mixto')),
    contingency_rate NUMERIC(4, 3) NOT NULL DEFAULT 0.100 CHECK (contingency_rate >= 0 AND contingency_rate < 1),
    selected_plan_title VARCHAR(120),
    estimated_total_ars INTEGER CHECK (estimated_total_ars >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_places_zone_id ON places(zone_id);
CREATE INDEX idx_places_category ON places(category);
CREATE INDEX idx_zone_distances_origin ON zone_distances(origin_zone_id);

COMMIT;