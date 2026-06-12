from datetime import datetime
from typing import Any

import sqlalchemy as sa
from geoalchemy2 import Geometry
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlmodel import Field, SQLModel


class Zone(SQLModel, table=True):
    __tablename__ = "zones"

    h3: str = Field(primary_key=True)
    geom: Any | None = Field(
        default=None,
        sa_column=sa.Column(Geometry("POLYGON", srid=4326), nullable=True),
    )
    barrio: str | None = None
    comuna: str | None = None
    municipio: str


class ZoneMetric(SQLModel, table=True):
    __tablename__ = "zone_metrics"

    h3: str = Field(foreign_key="zones.h3", primary_key=True)
    metric: str = Field(primary_key=True)
    period: str = Field(primary_key=True)
    value: float | None = None
    source: str
    updated_at: datetime | None = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True), server_default=sa.func.now()),
    )


class POI(SQLModel, table=True):
    __tablename__ = "pois"

    id: int | None = Field(default=None, primary_key=True)
    h3: str | None = Field(default=None, foreign_key="zones.h3")
    category: str
    subcategory: str | None = None
    name: str | None = None
    lat: float | None = None
    lng: float | None = None
    source: str
    source_id: str | None = None
    fetched_at: datetime | None = None


class Listing(SQLModel, table=True):
    __tablename__ = "listings"

    id: int | None = Field(default=None, primary_key=True)
    h3: str | None = Field(default=None, foreign_key="zones.h3")
    kind: str = Field(default="local_comercial")
    price: float | None = None
    area_m2: float | None = None
    price_m2: float | None = Field(
        default=None,
        sa_column=sa.Column(
            sa.Numeric,
            sa.Computed("price / NULLIF(area_m2, 0)", persisted=True),
            nullable=True,
        ),
    )
    lat: float | None = None
    lng: float | None = None
    source: str | None = None
    url_hash: str | None = Field(default=None, unique=True)
    scraped_at: datetime | None = None
    # NO name / phone / email — Ley 1581


class CrimeStat(SQLModel, table=True):
    __tablename__ = "crime_stats"

    id: int | None = Field(default=None, primary_key=True)
    barrio: str | None = None
    comuna: str | None = None
    municipio: str | None = None
    h3: str | None = None  # assigned via spatial intersection; nullable
    tipo: str  # 'hurto_personas' | 'hurto_comercio' | 'homicidio'
    casos: int | None = None
    period: str | None = None  # 'YYYY-MM'
    source: str | None = None


class BusinessTemplate(SQLModel, table=True):
    __tablename__ = "business_templates"

    slug: str = Field(primary_key=True)
    name: str | None = None
    weights: dict = Field(sa_column=sa.Column(JSONB, nullable=False))
    competitor_categories: list | None = Field(
        default=None, sa_column=sa.Column(ARRAY(sa.Text), nullable=True)
    )
    anchor_categories: list | None = Field(
        default=None, sa_column=sa.Column(ARRAY(sa.Text), nullable=True)
    )


class Score(SQLModel, table=True):
    __tablename__ = "scores"

    h3: str = Field(foreign_key="zones.h3", primary_key=True)
    business_slug: str = Field(foreign_key="business_templates.slug", primary_key=True)
    score: float | None = None  # 0–100
    components: dict | None = Field(
        default=None, sa_column=sa.Column(JSONB, nullable=True)
    )
    computed_at: datetime | None = None


class Report(SQLModel, table=True):
    __tablename__ = "reports"

    id: str = Field(primary_key=True)  # UUID stored as str; set by DB default
    user_id: str | None = None  # UUID; ties to Supabase Auth in Phase 5
    focus_h3: str | None = None
    business_slug: str | None = None
    payload: dict | None = Field(default=None, sa_column=sa.Column(JSONB, nullable=True))
    pdf_url: str | None = None
    share_token: str | None = Field(default=None, unique=True)
    created_at: datetime | None = Field(
        default=None,
        sa_column=sa.Column(sa.TIMESTAMP(timezone=True), server_default=sa.func.now()),
    )
