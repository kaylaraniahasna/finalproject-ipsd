
-- =====================================================
-- FINAL PROJECT IPSD
-- EARTHQUAKE ANALYTICS DATABASE SCHEMA
-- Database: PostgreSQL / Supabase
-- =====================================================

-- 1. FACT TABLE
CREATE TABLE IF NOT EXISTS earthquake_fact (
    id TEXT PRIMARY KEY,
    event_time TIMESTAMPTZ,
    magnitude DOUBLE PRECISION,
    depth DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    place TEXT,
    tsunami BOOLEAN DEFAULT FALSE
);

-- 2. QUARANTINE TABLE
CREATE TABLE IF NOT EXISTS earthquake_quarantine (
    id TEXT PRIMARY KEY,
    reject_reason TEXT,
    event_time TIMESTAMPTZ,
    magnitude DOUBLE PRECISION,
    depth DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    place TEXT
);

-- 3. SUMMARY MAGNITUDE
CREATE TABLE IF NOT EXISTS summary_magnitude (
    magnitude_category TEXT PRIMARY KEY,
    total_events BIGINT DEFAULT 0
);

-- 4. SUMMARY DEPTH
CREATE TABLE IF NOT EXISTS summary_depth (
    depth_category TEXT PRIMARY KEY,
    total_events BIGINT DEFAULT 0
);

-- 5. SUMMARY DAILY
CREATE TABLE IF NOT EXISTS summary_daily (
    event_date DATE PRIMARY KEY,
    total_events BIGINT DEFAULT 0
);

-- 6. SUMMARY REGION
CREATE TABLE IF NOT EXISTS summary_region (
    country TEXT PRIMARY KEY,
    location_region TEXT,
    total_events BIGINT DEFAULT 0
);

-- 7. PIPELINE AUDIT
CREATE TABLE IF NOT EXISTS pipeline_audit (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pipeline_name TEXT,
    execution_time TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    total_records BIGINT DEFAULT 0,
    valid_records BIGINT DEFAULT 0,
    quarantine_records BIGINT DEFAULT 0,
    status TEXT,
    error_message TEXT
);

-- =====================================================
-- INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_earthquake_event_time
ON earthquake_fact(event_time);

CREATE INDEX IF NOT EXISTS idx_earthquake_magnitude
ON earthquake_fact(magnitude);

CREATE INDEX IF NOT EXISTS idx_earthquake_depth
ON earthquake_fact(depth);

CREATE INDEX IF NOT EXISTS idx_earthquake_place
ON earthquake_fact(place);

-- =====================================================
-- END OF DATABASE SCHEMA
-- =====================================================
