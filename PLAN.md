# PLAN MVP — "DóndeAbro" (codename: `dondeabro`)

> Location intelligence self-serve para decidir dónde abrir un negocio en Colombia.
> Este documento es la especificación maestra para construir el MVP con Claude Code.
> Idioma: documentación en español, código/commits/identificadores en inglés.

---

## 1. Contexto y objetivo

**One-liner:** SaaS que genera en minutos un "Estudio de Zona" para un tipo de negocio dado, combinando demografía (DANE), competencia (POIs), seguridad, costo de arriendo comercial y accesibilidad, sobre un mapa interactivo con score por zona y una capa conversacional para preguntarle a los datos.

**Problema:** hoy esa decisión se toma con intuición o pagando consultoría costosa ($5–30M COP por estudio). No existe una opción self-serve, en español, con datos locales colombianos.

**Propuesta de valor:** "El estudio de localización que una consultora te cobra en millones y te entrega en semanas, aquí cuesta menos de $150.000 COP y tarda 60 segundos."

---

## 2. Decisiones de alcance v1 (cambiables, pero tomadas)

| Decisión | Elegido | Alternativa descartada (por ahora) | Razón |
|---|---|---|---|
| Ciudad inicial | Medellín + Valle de Aburrá | Bogotá | Validación en terreno (equipo local), portales de datos abiertos maduros (MEData, GeoMedellín), mercado menos saturado de consultoras. Bogotá = fase 2. |
| Cliente inicial | Self-serve: emprendedores, inmobiliarias comerciales, consultores | SaaS enterprise para cadenas | Ticket bajo pero ciclo de venta de días, no meses. Cadenas = upsell post-MVP con API y multi-sede. |
| Unidad de análisis | Hexágonos H3 resolución 9 (~0,1 km², lado ~175 m), etiquetados con barrio/comuna | Barrios como unidad | Los barrios son demasiado gruesos para elegir un local; los hexágonos son uniformes y comparables. El barrio se usa para UX y display. |
| Plantillas de negocio v1 | 8: café/panadería, restaurante, farmacia, gimnasio, barbería/belleza, tienda de conveniencia, ferretería, ropa | Plantillas custom | Cubren la mayoría de consultas de emprendedor; custom = post-MVP. |

**Lo que el MVP NO es (guardas de alcance — Claude Code: no construir esto):**
- No predice ventas ni facturación.
- No usa datos en tiempo real (todo es batch precalculado).
- No cubre todo el país (solo Valle de Aburrá v1).
- No tiene app móvil (web responsive sí).
- No permite SQL libre desde el LLM (solo tools parametrizadas).

---

## 3. Criterios de éxito

**Técnicos:**
- Estudio de Zona generado en < 60 segundos extremo a extremo.
- ≥ 5 fuentes de datos integradas por hexágono (demografía, estrato, POIs, crimen, arriendo).
- Cobertura: 100% de manzanas urbanas del Valle de Aburrá (10 municipios).
- Pipeline reproducible: `make ingest-all` reconstruye la base desde cero.
- Top-20 de zonas para una plantilla responde en < 300 ms.

**De negocio (4 semanas post-launch):**
- 10 estudios generados por usuarios externos.
- ≥ 3 pagos reales.
- 5 entrevistas de feedback documentadas.

---

## 4. Stack técnico

| Capa | Tecnología | Notas |
|---|---|---|
| Backend API | Python 3.12 + FastAPI + SQLModel | Stack ya dominado por el equipo. |
| Base de datos | PostgreSQL 16 + PostGIS + extensión `h3` | Supabase la incluye; alternativa: calcular H3 en Python con la lib `h3` y guardar el índice como texto. |
| ETL / pipelines | Python: httpx, pandas, geopandas, shapely; Playwright solo para scraping | Orquestación simple: Makefile + cron/GitHub Actions. Sin Airflow (overkill para MVP). |
| Frontend | Nuxt 3 + Vue 3 + MapLibre GL JS | Stack del equipo. MapLibre = open source, sin fees de Mapbox. |
| Tiles | tippecanoe → PMTiles servidos desde Cloudflare R2 | Tiles vectoriales estáticos = costo casi cero, sin tile server. |
| IA | Anthropic API. Narrativa de reportes y chat: `claude-sonnet-4-6`. Clasificación barata (tags OSM → categorías, limpieza de anuncios): `claude-haiku-4-5` | Verificar IDs de modelo vigentes en https://docs.claude.com/en/docs/about-claude/models antes de codificar. Tool use: https://docs.claude.com/en/api/overview |
| PDF | Plantilla HTML + WeasyPrint | Fallback: Playwright print-to-pdf. |
| Auth | Supabase Auth | Email + Google. |
| Pagos | Wompi (PSE, Nequi, tarjetas) o Mercado Pago | Decisión en Fase 5; Wompi favorece pagos colombianos, MP tiene suscripciones más maduras. |
| Deploy | API + workers: Railway o Fly.io · Front: Cloudflare Pages · DB: Supabase | Presupuesto objetivo: < USD 40/mes. |
| Telemetría | PostHog (cloud free tier) | Eventos: estudio_generado, zona_vista, pago. |

---

## 5. Fuentes de datos

> ⚠️ **Tarea obligatoria de Fase 1:** verificar las URLs exactas de cada dataset y documentarlas en `docs/data-sources.md` con fecha de verificación. Las entradas de abajo son los portales estables; los datasets específicos pueden haberse movido.

| # | Fuente | Qué aporta | Granularidad | Acceso | Refresco | Notas legales |
|---|---|---|---|---|---|---|
| 1 | DANE — Censo CNPV 2018 (Geoportal DANE) | Población, viviendas, sexo/edad, educación | Manzana | Shapefile/CSV descarga | Estático | Dato público. Base de la capa de demanda. |
| 2 | DANE — Marco Geoestadístico Nacional (MGN) | Geometrías: manzanas, secciones, municipios | Manzana | Shapefile | Estático | Geometrías oficiales. |
| 3 | DANE — Proyecciones de población | Factor de ajuste 2018 → año actual | Municipio | CSV | Anual | Multiplicador simple sobre censo. |
| 4 | Estratificación (GeoMedellín / MEData; IDECA para Bogotá fase 2) | Estrato socioeconómico | Lado de manzana | Geo descarga | Casi estático | Proxy de ingreso #1. |
| 5 | Catastro Medellín | Avalúo catastral por m² | Predio → agregar a hex | Datos abiertos | Anual | Proxy de ingreso #2 + costo de zona. |
| 6 | OpenStreetMap (Overpass API) | POIs: competencia + anclas (bancos, colegios, estaciones, supermercados) | Punto | API | Mensual | Licencia ODbL: atribuir "© OpenStreetMap contributors"; la BD derivada de POIs hereda ODbL. |
| 7 | Seguridad: Policía Nacional (datos.gov.co, API Socrata) + SISC/MEData | Hurto a personas/comercio, homicidios | Barrio/comuna donde exista; municipio como fallback | CSV / API Socrata | Mensual | datos.gov.co usa licencia CC BY-SA 4.0: uso comercial permitido con atribución. |
| 8 | Arriendo comercial: scraping de Fincaraíz, Metrocuadrado, Ciencuadras (categoría "local comercial en arriendo") | $/m² por zona | Anuncio → mediana por hex | Scraper propio | Semanal | Guardar SOLO: precio, área, coordenada aproximada, fecha, hash de URL. NUNCA nombres ni teléfonos (Ley 1581). Respetar robots.txt y rate limits. |
| 9 | Movilidad: GTFS (Metro de Medellín si está publicado) + paradas/estaciones de OSM | Accesibilidad por transporte | Punto/parada | Descarga | Semestral | Si no hay GTFS abierto, OSM cubre estaciones y paradas. |
| 10 | (Opcional v1.1) DANE ECV / GEIH | Indicadores de calidad de vida e ingreso por ciudad | Ciudad | Microdatos/CSV | Anual | Enriquece la narrativa del reporte, no el score por hex. |

**Regla de oro:** ninguna fuente con datos personales identificables entra a la base. Todo se agrega a nivel hexágono/barrio.

---

## 6. Modelo de datos (DDL orientativo)

```sql
-- Unidad de análisis
CREATE TABLE zones (
  h3        TEXT PRIMARY KEY,           -- índice H3 res 9
  geom      GEOMETRY(POLYGON, 4326),
  barrio    TEXT,
  comuna    TEXT,
  municipio TEXT NOT NULL
);

-- Métricas en formato largo (flexible: agregar métricas sin migrar)
CREATE TABLE zone_metrics (
  h3         TEXT REFERENCES zones(h3),
  metric     TEXT NOT NULL,             -- ej: 'pop_total', 'pop_density', 'estrato_avg', 'avaluo_m2'
  value      NUMERIC,
  period     TEXT,                      -- ej: '2018', '2026-04'
  source     TEXT NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (h3, metric, period)
);

CREATE TABLE pois (
  id          BIGSERIAL PRIMARY KEY,
  h3          TEXT REFERENCES zones(h3),
  category    TEXT NOT NULL,            -- taxonomía propia (12 categorías)
  subcategory TEXT,
  name        TEXT,
  lat NUMERIC, lng NUMERIC,
  source      TEXT NOT NULL,            -- 'osm'
  source_id   TEXT,
  fetched_at  TIMESTAMPTZ
);

CREATE TABLE listings (
  id         BIGSERIAL PRIMARY KEY,
  h3         TEXT REFERENCES zones(h3),
  kind       TEXT DEFAULT 'local_comercial',
  price      NUMERIC,
  area_m2    NUMERIC,
  price_m2   NUMERIC GENERATED ALWAYS AS (price / NULLIF(area_m2,0)) STORED,
  lat NUMERIC, lng NUMERIC,             -- coordenada aproximada del anuncio
  source     TEXT,
  url_hash   TEXT UNIQUE,               -- dedupe
  scraped_at TIMESTAMPTZ
);
-- PROHIBIDO: columnas de nombre, teléfono, email del anunciante.

CREATE TABLE crime_stats (
  id      BIGSERIAL PRIMARY KEY,
  barrio  TEXT, comuna TEXT, municipio TEXT,
  h3      TEXT,                         -- nullable: se asigna por intersección espacial
  tipo    TEXT NOT NULL,                -- 'hurto_personas', 'hurto_comercio', 'homicidio'
  casos   INTEGER,
  period  TEXT,                         -- 'YYYY-MM'
  source  TEXT
);

CREATE TABLE business_templates (
  slug                 TEXT PRIMARY KEY,  -- 'cafe', 'farmacia', ...
  name                 TEXT,
  weights              JSONB NOT NULL,    -- pesos por componente del score
  competitor_categories TEXT[],           -- categorías POI que cuentan como competencia
  anchor_categories     TEXT[]            -- categorías POI que cuentan como anclas
);

CREATE TABLE scores (
  h3            TEXT REFERENCES zones(h3),
  business_slug TEXT REFERENCES business_templates(slug),
  score         NUMERIC,                 -- 0–100
  components    JSONB,                   -- desglose explicable
  computed_at   TIMESTAMPTZ,
  PRIMARY KEY (h3, business_slug)
);

-- Producto
CREATE TABLE users   (...);              -- delegar a Supabase Auth + tabla profile
CREATE TABLE reports (
  id          UUID PRIMARY KEY,
  user_id     UUID,
  focus_h3    TEXT,                      -- o polygon GEOMETRY si seleccionó área
  business_slug TEXT,
  payload     JSONB,                     -- datos estructurados que alimentaron la narrativa
  pdf_url     TEXT,
  share_token TEXT UNIQUE,
  created_at  TIMESTAMPTZ DEFAULT now()
);
```

---

## 7. Motor de scoring v1

Para cada hexágono `h` y plantilla `t`, se calculan 5 componentes normalizados por percentil **dentro de la ciudad** (z → percentil 0–100):

```
DEMANDA(h)       = w1·pct(pop_density) + w2·pct(ingreso_proxy)        # ingreso_proxy = mezcla estrato + avalúo m²
COMPETENCIA(h)   = 100 - pct(densidad de POIs de competitor_categories en h y vecinos k=1)
ACCESIBILIDAD(h) = pct(paradas/estaciones a ≤500 m) ·0.6 + pct(densidad de anclas) ·0.4
SEGURIDAD(h)     = 100 - pct(tasa de hurtos+homicidios del barrio, por 10k hab)
COSTO(h)         = 100 - pct(mediana price_m2 de listings en h y vecinos k=1)

SCORE(h,t) = Σ weights[t]·componente   →  0–100
GAP(h,t)   = alta DEMANDA + alta COMPETENCIA(invertida)  # "demanda sin atender"
```

Reglas:
- **Explicabilidad obligatoria:** el JSON `components` se expone siempre en API y reporte. Nunca un score sin desglose.
- **Vecindario:** competencia y costo se calculan incluyendo el anillo k=1 de H3 (los clientes caminan más de 175 m).
- **Datos faltantes:** si un hex no tiene listings, heredar la mediana del barrio; si tampoco, del municipio, y marcar `confidence: low` en components.
- **Pesos iniciales** (seeds JSON, ejemplo café): demanda 0.30, competencia 0.25, accesibilidad 0.20, seguridad 0.10, costo 0.15. Calibrar manualmente contra 5 zonas que el equipo conoce bien (sanity check con conocimiento local de Medellín) antes del launch.
- **v2 (post-MVP, no construir ahora):** modelo gravitacional de Huff, proxies de foot traffic, supervivencia de negocios.

---

## 8. Plan por fases (~6 semanas, una sesión de Claude Code por fase)

> Flujo recomendado por fase: (1) Claude Code lee este documento y el CLAUDE.md, (2) propone un plan de implementación de la fase, (3) el humano aprueba, (4) implementa con tests, (5) se actualiza CLAUDE.md con el estado.

### Fase 0 — Andamiaje (días 1–2)
- Monorepo: `apps/api` (FastAPI), `apps/web` (Nuxt 3), `pipelines/` (ETL), `infra/` (docker, IaC ligera), `docs/`.
- `docker-compose.yml`: Postgres 16 + PostGIS (+ extensión h3 si la imagen lo permite).
- FastAPI con `/health`, migraciones con Alembic, esquema de §6 creado.
- Nuxt con MapLibre y mapa base centrado en el Valle de Aburrá.
- CI: ruff + pytest (api/pipelines), eslint + vitest (web).
- **Criterio de aceptación:** `make dev` levanta DB + API + web; `make test` pasa en verde.

### Fase 1 — Núcleo geográfico (semana 1)
- Descargar y documentar: MGN (manzanas Valle de Aburrá), CNPV 2018 por manzana, estratificación, avalúos catastrales. Registrar URLs verificadas en `docs/data-sources.md`.
- Generar hexágonos H3 res 9 que cubran el área urbana; asignar barrio/comuna/municipio por intersección dominante.
- Agregación manzana → hex (población ponderada por área de intersección).
- Poblar `zone_metrics`: pop_total, pop_density, estrato_avg, avaluo_m2.
- Generar tiles: GeoJSON → tippecanoe → PMTiles → subir a R2 (o servir local en dev).
- **Criterio de aceptación:** choropleth de densidad poblacional navegable en el mapa; consulta "hexágonos de Envigado con estrato ≥ 4" resuelve correctamente en SQL.

### Fase 2 — Capas de mercado (semana 2)
- **POIs:** ingesta Overpass para los 10 municipios; mapear tags OSM → taxonomía propia de 12 categorías (usar `claude-haiku-4-5` en batch para los tags ambiguos; cachear el mapeo en un JSON versionado).
- **Crimen:** ingesta de hurtos/homicidios (SISC/MEData y/o datos.gov.co); normalizar a tasa por 10k hab; asignar a hex vía barrio.
- **Arriendos:** scraper de UN portal primero (el de mejor estructura HTML). Dedupe por url_hash + (geom aproximada, precio, área). Rate limit ≤ 1 req/2s, user-agent identificable, respetar robots.txt. Agregar mediana price_m2 por hex (con vecindario k=1).
- **Criterio de aceptación:** 3 capas conmutables en el mapa (POIs por categoría, crimen, $/m²); ≥ 500 listings deduplicados en DB.

### Fase 3 — Scoring + API (semana 3)
- Seeds de `business_templates` (8 plantillas con pesos).
- Job batch `make compute-scores` que llena `scores` para todas las plantillas.
- Endpoints REST (ver §9) + buscador de barrio/dirección (geocoding con Nominatim, con caché).
- Front: selector de plantilla → choropleth de score, panel lateral con desglose de componentes al hacer clic en un hex.
- **Criterio de aceptación:** "top 20 hexágonos para café en Envigado" responde < 300 ms; los componentes del score se ven en UI.

### Fase 4 — Estudio de Zona (semana 4)
- Flujo: usuario fija un punto o dibuja un polígono → backend arma `payload` estructurado (todas las métricas, comparación con 2 zonas alternativas sugeridas) → `claude-sonnet-4-6` redacta la narrativa sección por sección **solo con las cifras del payload** (system prompt prohíbe inventar números; cada cifra del texto debe existir en el payload).
- Render HTML con plantilla (gráficos como SVG server-side o imágenes estáticas del mapa) → WeasyPrint → PDF en R2 → `share_token` para link público.
- **Criterio de aceptación:** PDF de 6–8 páginas en < 60 s; cero números en la narrativa que no estén en el payload (test automatizado: extraer números del texto y verificar pertenencia al payload).

### Fase 5 — Chat + monetización + launch (semanas 5–6)
- Chat con tool use (ver §10) sobre rol de DB read-only.
- Auth (Supabase) + paywall: 1 estudio gratis, luego compra por estudio o suscripción (Wompi o Mercado Pago — decidir aquí).
- Landing con demo en vivo (mapa público con score limitado a 1 plantilla).
- Deploy completo + PostHog + Sentry.
- **Criterio de aceptación:** flujo registro → pago → estudio funciona extremo a extremo en producción con un pago real de prueba.

---

## 9. API (resumen de endpoints)

```
GET  /api/zones?municipio=&bbox=                  → hexágonos + metadatos básicos
GET  /api/scores?business={slug}&municipio=&min=  → scores para choropleth
GET  /api/zones/{h3}                              → métricas completas + componentes de score
POST /api/zones/compare        body: {h3_list, business_slug}
POST /api/reports              body: {focus_h3 | polygon, business_slug}   → report_id (async)
GET  /api/reports/{id}                            → estado + pdf_url + payload
GET  /r/{share_token}                             → vista pública del reporte
```

---

## 10. Capa conversacional — spec de tools

El chat usa la Anthropic API con tool use. **El modelo nunca genera SQL.** Cada tool es una consulta parametrizada sobre un rol read-only.

```json
[
  {"name": "find_zones",
   "input": {"business_slug": "str", "municipio": "str?", 
             "min_score": "int?", "max_rent_m2": "num?", "estrato_range": "[int,int]?",
             "limit": "int<=20"}},
  {"name": "zone_details",  "input": {"h3": "str"}},
  {"name": "compare_zones", "input": {"h3_list": "[str]<=4", "business_slug": "str"}},
  {"name": "create_report", "input": {"h3": "str", "business_slug": "str"}}
]
```

Reglas del system prompt del chat:
- Responder solo con datos devueltos por tools; si no hay tool que responda, decirlo.
- Citar siempre el barrio + municipio al referirse a un hexágono.
- Si el usuario pide algo fuera del Valle de Aburrá, explicar el alcance actual.
- Máximo 6 tool calls por turno.

---

## 11. Estudio de Zona — estructura del reporte

1. **Resumen ejecutivo** — score, veredicto en 3 frases, semáforo por componente.
2. **Perfil demográfico** — población, densidad, estrato, comparación vs mediana de la ciudad.
3. **Competencia y anclas** — mapa de POIs, conteo por categoría, índice de saturación.
4. **Seguridad** — tasas por tipo, tendencia 12 meses, comparación vs ciudad.
5. **Costos de arriendo** — mediana $/m², rango, nº de locales disponibles ahora.
6. **Accesibilidad** — transporte, anclas de tráfico.
7. **Alternativas** — comparación con 2 zonas similares con mejor score.
8. **Limitaciones y fuentes** — fecha de cada dataset, atribuciones (DANE, OSM, datos.gov.co), disclaimer.

Tono: consultor senior, español colombiano, directo, sin adjetivos vacíos. Toda cifra con fuente.

---

## 12. Legal y guardrails (no negociables)

- **datos.gov.co:** licencia CC BY-SA 4.0 → uso comercial permitido con atribución. Footer de "Fuentes" en app y reportes.
- **OSM:** atribución "© OpenStreetMap contributors" (ODbL).
- **Scraping:** solo campos del anuncio necesarios para el agregado; **cero PII** (sin nombres, teléfonos, emails — Ley 1581 de protección de datos). Respetar robots.txt; si un portal bloquea, no evadir el bloqueo: buscar fuente alternativa.
- **Google Places: NO usar para almacenar datos** (sus ToS prohíben el caching persistente). Solo OSM y fuentes abiertas.
- **Disclaimer en cada reporte:** estimaciones a partir de fuentes públicas; no constituye asesoría de inversión.
- El LLM nunca ejecuta SQL libre ni recibe credenciales; solo tools parametrizadas con rol read-only.

---

## 13. Variables de entorno

```
DATABASE_URL=
ANTHROPIC_API_KEY=
R2_ACCOUNT_ID= / R2_ACCESS_KEY= / R2_SECRET= / R2_BUCKET=
SUPABASE_URL= / SUPABASE_ANON_KEY= / SUPABASE_SERVICE_KEY=
PAYMENTS_PROVIDER=wompi|mercadopago  + llaves correspondientes
POSTHOG_KEY=
SENTRY_DSN=
SCRAPER_USER_AGENT="DondeAbroBot/0.1 (+https://dondeabro.co/bot)"
```

---

## 14. Para Claude Code

### 14.1 Cómo usar este documento
1. Guardar este archivo como `PLAN.md` en la raíz del repo.
2. Crear `CLAUDE.md` con el contenido de §14.2.
3. Una sesión por fase. Abrir con el prompt de §14.3 (Fase 0) y adaptarlo en fases siguientes.
4. Pedir siempre plan antes de código; tests primero en pipelines (son la parte frágil).
5. Al cerrar cada fase: actualizar la sección "Estado actual" de CLAUDE.md.

Docs de referencia: https://docs.claude.com/en/docs/claude-code/overview

### 14.2 CLAUDE.md sugerido (copiar al repo)

```markdown
# DóndeAbro

Location intelligence self-serve para elegir dónde abrir un negocio (Valle de Aburrá, Colombia).
La especificación completa vive en PLAN.md — leerla antes de cualquier cambio estructural.

## Estado actual
- Fase: 0 (andamiaje)  ← actualizar al cerrar cada fase
- Pendientes conocidos: —

## Comandos
- `make dev`            # levanta DB + API + web
- `make test`           # pytest + vitest
- `make ingest-all`     # reconstruye datos desde cero
- `make compute-scores` # recalcula scores batch

## Convenciones
- Código, commits e identificadores en inglés; docs en español.
- Python: ruff + typing estricto; tests con pytest. Vue: Composition API + script setup.
- Migraciones SOLO con Alembic. Nunca editar tablas a mano.
- Commits convencionales (feat:, fix:, data:, docs:).

## Reglas duras (ver PLAN.md §12)
- Cero PII en `listings` (sin nombres/teléfonos/emails).
- El LLM nunca genera SQL: solo tools parametrizadas, rol read-only.
- Scraping: respetar robots.txt y rate limit ≤ 1 req/2s por dominio.
- No usar Google Places como fuente de almacenamiento.
- Todo score expone su desglose en `components`.

## Qué NO construir (alcance MVP)
Predicción de ventas, tiempo real, cobertura nacional, app móvil, plantillas custom.
```

### 14.3 Prompt inicial sugerido (Fase 0)

```text
Lee PLAN.md completo y CLAUDE.md. Vamos a ejecutar la Fase 0 (andamiaje).

Antes de escribir código: proponme la estructura exacta del monorepo, el
docker-compose, y la lista de tareas en orden, con cualquier duda o decisión
que necesites de mi parte. Cuando apruebe el plan, implementa con tests y
deja `make dev` y `make test` funcionando. No avances a Fase 1.
```

---

## 15. Backlog post-MVP (no construir aún)

- Bogotá (IDECA + Datos Abiertos Bogotá) y luego Cali/Barranquilla.
- Modo "cadena": multi-sede, canibalización entre puntos, API pública.
- Alertas: "se publicó un local en una de tus 10 zonas top" (reusa el scraper).
- Entrega de estudios por WhatsApp (sinergia con la infraestructura Chatwoot existente del equipo).
- Modelo Huff + proxies de foot traffic; calibración con datos reales de clientes.
- Plantillas de negocio personalizadas (el usuario define competencia/anclas).
- English UI para fondos/franquicias internacionales.

---

## 16. Pricing y unit economics (hipótesis para validar)

| Concepto | Valor |
|---|---|
| Infra mensual | USD 25–40 |
| Costo IA por estudio (~10–20k tokens Sonnet) | ~USD 0,05–0,15 |
| Precio por estudio individual | $99.000–149.000 COP |
| Suscripción consultor/inmobiliaria (estudios ilimitados + comparador) | $299.000–499.000 COP/mes |
| Cadenas (post-MVP: multi-usuario + API) | $2–5M COP/mes |

Margen bruto por estudio > 95%. El costo real del negocio es adquisición, no infraestructura → la landing con demo pública del mapa es la herramienta de venta principal.
