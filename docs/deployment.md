# Despliegue en Railway

Arquitectura de producción (según PLAN.md §4):

| Componente | Dónde | Notas |
|---|---|---|
| Base de datos | **Supabase** (incluye PostGIS) | Railway ofrece Postgres también, pero Supabase incluye Auth y viene con PostGIS activado |
| API (FastAPI) | **Railway** | Un servicio apuntando a `apps/api/` |
| Frontend (Nuxt) | **Cloudflare Pages** | Build estático con `nuxt generate` |
| Pipelines / crons | **GitHub Actions** scheduled | Sin infra extra |

## API en Railway — paso a paso

1. Crear proyecto en Railway y añadir un **nuevo servicio → GitHub repo**.
2. En la configuración del servicio:
   - **Root Directory**: `apps/api`
   - **Dockerfile Path**: `apps/api/Dockerfile`
3. Variables de entorno (Settings → Variables):
   ```
   DATABASE_URL=postgresql+asyncpg://<user>:<pass>@<supabase-host>:5432/postgres
   ANTHROPIC_API_KEY=...
   # resto del .env.example
   ```
4. Railway detecta el `Dockerfile` automáticamente. El `CMD` del Dockerfile arranca `uvicorn` en el puerto 8000; Railway lo expone via su proxy HTTPS.
5. Correr migraciones una vez:
   - En la pestaña **Deploy → Run Command**: `alembic upgrade head`
   - O conectar a la DB de Supabase localmente y correr `make migrate` con el `DATABASE_URL` de producción.

## Frontend en Cloudflare Pages

1. Conectar el repo en Cloudflare Pages.
2. Configuración de build:
   - **Framework preset**: Nuxt.js
   - **Build command**: `npm run generate`
   - **Build output directory**: `.output/public`
   - **Root directory**: `apps/web`
3. Variable de entorno:
   ```
   NUXT_PUBLIC_API_BASE=https://<tu-api>.railway.app
   ```

## Supabase — activar PostGIS

En el SQL editor de Supabase ejecutar una vez:
```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```
Luego correr la migración inicial.
