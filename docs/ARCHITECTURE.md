# Arquitectura — ContadorMX

Este documento detalla las decisiones de diseño del backend, el pipeline RAG y la
estrategia de despliegue híbrido.

---

## 1. Visión general

ContadorMX separa **presentación** (frontend estático en Nginx/Cloud Run) de **lógica**
(backend FastAPI) y de **inferencia** (vLLM sobre GPU local). El objetivo es servir la app
públicamente desde la nube mientras el modelo de lenguaje —la parte cara y sensible a
privacidad— corre en hardware propio.

```
Usuario ─HTTPS─▶ Frontend (Cloud Run) ─HTTPS─▶ Backend FastAPI
                                                   │
                        ┌──────────────────────────┼───────────────────────┐
                        ▼                           ▼                       ▼
                  PostgreSQL 16               Redis 7 (rate limit)   Servicio LLM híbrido
                (usuarios, chats,                                    ┌───────────────────┐
                 wizard, recordatorios)                             │ vLLM local (GPU)  │
                                                                    │   ↓ fallback      │
                                          ChromaDB (RAG) ◀──────────│ OpenAI            │
                                          embeddings multilingües   │   ↓ fallback      │
                                                                    │ Anthropic Claude  │
                                                                    └───────────────────┘
```

---

## 2. Backend (FastAPI)

**Punto de entrada:** `backend/app.py`

- `lifespan` crea las tablas (`Base.metadata.create_all`) al arrancar.
- Middlewares: CORS (configurable por `CORS_ORIGINS`) y `RateLimitMiddleware` (Redis).
- Routers montados: `health`, `auth`, `calculators`, `chat`, `wizard`, `calendar`.

**Configuración:** `backend/config.py` usa `pydantic-settings`, leyendo de `.env`. Incluye
parámetros de DB, Redis, JWT, vLLM, fallbacks LLM y RAG (chunk size, top-k, modelo de
embeddings).

### Capas

| Capa       | Carpeta            | Responsabilidad                                             |
|------------|--------------------|-------------------------------------------------------------|
| Routers    | `routers/`         | Endpoints HTTP; validan con schemas y delegan a services.   |
| Schemas    | `schemas/`         | Contratos Pydantic (request/response). Se definen primero.  |
| Services   | `services/`        | Lógica de negocio: cálculos, RAG, LLM, wizard, calendario.  |
| Fiscal data| `fiscal_data/`     | Constantes/tablas fiscales 2026 (sin lógica).               |
| Models     | `models/`*         | Modelos SQLAlchemy (User, ChatConversation, WizardSession…). |
| Auth       | `auth/`            | Creación/verificación de JWT y dependencias de sesión.      |
| Database   | `database/`        | Engine, `get_db` y `Base` declarativa.                      |
| Middleware | `middleware/`      | Rate limiting por IP con Redis.                             |

> *Ver la nota de la sección 6 sobre el paquete `models/`.

---

## 3. Pipeline RAG

El chatbot fiscal usa Retrieval-Augmented Generation para responder con base en fuentes
legales verificables en lugar de conocimiento paramétrico del modelo.

1. **Indexado** (`services/document_indexer.py`, `services/rag_service.py`)
   - Lee el corpus de `knowledge_base/` (Markdown: leyes, guías SAT, reforma 2026, sociedades).
   - Trocea en chunks (`RAG_CHUNK_SIZE=800`, `RAG_CHUNK_OVERLAP=150`).
   - Genera embeddings con `paraphrase-multilingual-MiniLM-L12-v2` (sentence-transformers).
   - Persiste en ChromaDB (`data/chroma_db`).

2. **Consulta** (`services/rag_chain_service.py`)
   - Recupera los `RAG_TOP_K=5` chunks más relevantes.
   - Construye el prompt con el contexto recuperado.
   - Llama al servicio LLM híbrido para generar la respuesta.

---

## 4. Servicio LLM híbrido

`services/llm_service.py` (`HybridLLMService`) implementa fallback en cascada:

1. **vLLM local** (GPU) — servidor OpenAI-compatible. Primario por costo y privacidad.
2. **OpenAI** (`gpt-4o-mini`) — si vLLM no responde.
3. **Anthropic Claude** — fallback secundario.

Los clientes de OpenAI/Anthropic se inicializan de forma perezosa y solo si hay API key
configurada. Parámetros de generación: `LLM_MAX_TOKENS=700`, `LLM_TEMPERATURE=0.3`.

### Parámetros de vLLM (producción)

Definidos en `docker-compose.yml`, no negociables sin justificación:

| Parámetro                | Valor          |
|--------------------------|----------------|
| `gpu-memory-utilization` | `0.85`         |
| `max-model-len`          | `4096`         |
| `dtype`                  | `float16`      |
| `max-num-seqs`           | `8`            |

---

## 5. Datos y cálculos fiscales

Las calculadoras son **deterministas** (no usan LLM) y se apoyan en las tablas de
`fiscal_data/`:

- `isr_calculator.py` — ISR de personas físicas: régimen general (Art. 96/152 LISR, con
  subsidio al empleo) y RESICO (tablas mensuales/anuales, con validación de límite de ingresos).
- `iva_calculator.py` — IVA con tasas de `iva_rates.py` e IVA acreditable.
- `imss_calculator.py` — cuotas obrero-patronales según `imss_quotas_2026.py` y UMA.
- `regime_comparator.py` — compara la carga fiscal entre regímenes.
- `fiscal_calendar.py` — genera obligaciones desde `calendar_dates_2026.py`, filtrables por
  régimen y tipo de persona.

Separar los **datos** (`fiscal_data/`) de la **lógica** (`services/`) permite actualizar
tasas y tablas cada ejercicio fiscal sin tocar los algoritmos.

---

## 6. Persistencia

- **PostgreSQL** guarda usuarios, conversaciones/mensajes de chat, sesiones de wizard y
  recordatorios de calendario. Migraciones con **Alembic** (`backend/alembic/`).
- **Redis** respalda el rate limiting por IP.
- **ChromaDB** (en disco, `data/chroma_db`) es el índice vectorial del RAG.

> **Nota sobre `backend/models/`:** los routers importan `models.user`,
> `models.conversation`, `models.wizard_session` y `models.calendar_event`, pero el paquete
> `backend/models/` no está presente en el árbol actual. Además, la regla `models/` de
> `.gitignore` (pensada para pesos de modelos ML en `./models`) ignora cualquier carpeta con
> ese nombre. Por eso `.gitignore` ancla esa regla a la raíz (`/models/`) para no excluir el
> paquete Python. Este paquete de modelos SQLAlchemy debe existir para que el backend arranque.

---

## 7. Despliegue híbrido

| Componente | Dónde corre            | Cómo se expone                    |
|------------|------------------------|-----------------------------------|
| Frontend   | GCP Cloud Run          | URL pública HTTPS                 |
| Backend    | Local (Docker) o Cloud Run | Cloudflare Tunnel (HTTPS)     |
| vLLM       | Máquina local con GPU  | Red interna hacia el backend      |
| PostgreSQL/Redis | Local (Docker)   | Red interna `contadormx-network`  |

`scripts/deploy.sh` orquesta el flujo completo: levanta los containers, abre el Cloudflare
Tunnel (guardando el PID en `.tunnel.pid`) y despliega el frontend a Cloud Run apuntándolo a
la URL del tunnel. `scripts/deploy-to-cloudrun.sh` hace solo el paso del frontend.

**Motivación:** privacidad total en la inferencia (los datos fiscales del usuario no salen a
un tercero) y ~95% de ahorro frente a una API de LLM externa.

---

**Última actualización:** 2026-07-01
