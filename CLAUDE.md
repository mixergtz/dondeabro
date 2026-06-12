# DóndeAbro

Location intelligence self-serve para elegir dónde abrir un negocio (Valle de Aburrá, Colombia).
La especificación completa vive en PLAN.md — leerla antes de cualquier cambio estructural.

## Estado actual
- Fase: 0 (andamiaje) ✅ COMPLETADA
- Pendientes conocidos: generar `uv.lock` commiteable una vez que el equipo tenga uv instalado (`cd apps/api && uv lock`)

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
