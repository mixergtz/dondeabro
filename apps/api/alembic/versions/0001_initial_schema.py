"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-12

"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.execute("""
        CREATE TABLE zones (
            h3        TEXT PRIMARY KEY,
            geom      GEOMETRY(POLYGON, 4326),
            barrio    TEXT,
            comuna    TEXT,
            municipio TEXT NOT NULL
        )
    """)
    op.execute("CREATE INDEX idx_zones_geom ON zones USING GIST (geom)")

    op.execute("""
        CREATE TABLE zone_metrics (
            h3         TEXT NOT NULL REFERENCES zones(h3),
            metric     TEXT NOT NULL,
            value      NUMERIC,
            period     TEXT NOT NULL,
            source     TEXT NOT NULL,
            updated_at TIMESTAMPTZ DEFAULT now(),
            PRIMARY KEY (h3, metric, period)
        )
    """)

    op.execute("""
        CREATE TABLE pois (
            id          BIGSERIAL PRIMARY KEY,
            h3          TEXT REFERENCES zones(h3),
            category    TEXT NOT NULL,
            subcategory TEXT,
            name        TEXT,
            lat         NUMERIC,
            lng         NUMERIC,
            source      TEXT NOT NULL,
            source_id   TEXT,
            fetched_at  TIMESTAMPTZ
        )
    """)

    op.execute("""
        CREATE TABLE listings (
            id         BIGSERIAL PRIMARY KEY,
            h3         TEXT REFERENCES zones(h3),
            kind       TEXT DEFAULT 'local_comercial',
            price      NUMERIC,
            area_m2    NUMERIC,
            price_m2   NUMERIC GENERATED ALWAYS AS (price / NULLIF(area_m2, 0)) STORED,
            lat        NUMERIC,
            lng        NUMERIC,
            source     TEXT,
            url_hash   TEXT UNIQUE,
            scraped_at TIMESTAMPTZ
        )
    """)

    op.execute("""
        CREATE TABLE crime_stats (
            id        BIGSERIAL PRIMARY KEY,
            barrio    TEXT,
            comuna    TEXT,
            municipio TEXT,
            h3        TEXT,
            tipo      TEXT NOT NULL,
            casos     INTEGER,
            period    TEXT,
            source    TEXT
        )
    """)

    op.execute("""
        CREATE TABLE business_templates (
            slug                  TEXT PRIMARY KEY,
            name                  TEXT,
            weights               JSONB NOT NULL,
            competitor_categories TEXT[],
            anchor_categories     TEXT[]
        )
    """)

    op.execute("""
        CREATE TABLE scores (
            h3            TEXT NOT NULL REFERENCES zones(h3),
            business_slug TEXT NOT NULL REFERENCES business_templates(slug),
            score         NUMERIC,
            components    JSONB,
            computed_at   TIMESTAMPTZ,
            PRIMARY KEY (h3, business_slug)
        )
    """)

    op.execute("""
        CREATE TABLE reports (
            id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id       UUID,
            focus_h3      TEXT,
            business_slug TEXT,
            payload       JSONB,
            pdf_url       TEXT,
            share_token   TEXT UNIQUE,
            created_at    TIMESTAMPTZ DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS reports")
    op.execute("DROP TABLE IF EXISTS scores")
    op.execute("DROP TABLE IF EXISTS business_templates")
    op.execute("DROP TABLE IF EXISTS crime_stats")
    op.execute("DROP TABLE IF EXISTS listings")
    op.execute("DROP TABLE IF EXISTS pois")
    op.execute("DROP TABLE IF EXISTS zone_metrics")
    op.execute("DROP TABLE IF EXISTS zones")
