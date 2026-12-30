CREATE TABLE IF NOT EXISTS earthquake_fact (
  id TEXT PRIMARY KEY, event_time TIMESTAMPTZ NOT NULL, magnitude DOUBLE PRECISION,
  depth DOUBLE PRECISION, latitude DOUBLE PRECISION, longitude DOUBLE PRECISION,
  place TEXT, location_region TEXT, magnitude_category TEXT, depth_category TEXT,
  event_date_utc DATE, event_hour_utc INTEGER, day_of_week TEXT,
  tsunami BOOLEAN, alert TEXT, event_type TEXT, significance INTEGER
);
CREATE TABLE IF NOT EXISTS earthquake_quarantine (
  id TEXT PRIMARY KEY, reject_reason TEXT, event_time TIMESTAMPTZ, magnitude DOUBLE PRECISION,
  depth DOUBLE PRECISION, latitude DOUBLE PRECISION, longitude DOUBLE PRECISION, place TEXT
);
CREATE TABLE IF NOT EXISTS summary_magnitude (magnitude_category TEXT PRIMARY KEY, total_events BIGINT);
CREATE TABLE IF NOT EXISTS summary_depth (depth_category TEXT PRIMARY KEY, total_events BIGINT);
CREATE TABLE IF NOT EXISTS summary_daily (event_date_utc DATE PRIMARY KEY, total_events BIGINT);
CREATE TABLE IF NOT EXISTS summary_hourly_utc (event_hour_utc INTEGER PRIMARY KEY, total_events BIGINT);
CREATE TABLE IF NOT EXISTS summary_region (location_region TEXT PRIMARY KEY, total_events BIGINT);
CREATE TABLE IF NOT EXISTS pipeline_audit (
  run_id TEXT PRIMARY KEY, window_start_utc TIMESTAMPTZ, window_end_utc TIMESTAMPTZ,
  raw_count BIGINT, clean_count BIGINT, rejected_count BIGINT,
  execution_duration_sec DOUBLE PRECISION, status TEXT
);
CREATE INDEX IF NOT EXISTS idx_fact_time ON earthquake_fact(event_time);
CREATE INDEX IF NOT EXISTS idx_fact_region ON earthquake_fact(location_region);
CREATE INDEX IF NOT EXISTS idx_fact_mag ON earthquake_fact(magnitude);
CREATE INDEX IF NOT EXISTS idx_fact_depth ON earthquake_fact(depth);