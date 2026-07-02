# ContadorMX — Asistente Fiscal Inteligente para México 2026

Aplicación web que ayuda a personas físicas y morales en México a entender y cumplir
sus obligaciones fiscales bajo la reforma fiscal 2026. Combina un **chatbot RAG** sobre
leyes y guías del SAT, **calculadoras fiscales** (ISR, IVA, IMSS), un **wizard** de
recomendación de régimen y un **calendario** de obligaciones fiscales.

La inferencia LLM corre en una **GPU local con vLLM** (privacidad total, ~95% de ahorro
frente a APIs externas), con fallback automático a OpenAI y Anthropic.

---

## Características

- **Chatbot fiscal (RAG)** — responde preguntas sobre ISR, IVA, RESICO, altas en el SAT y
  la reforma 2026, citando la base de conocimiento (ChromaDB + embeddings multilingües).
- **Calculadoras**
  - ISR de personas físicas (régimen general y RESICO, mensual/anual, con subsidio al empleo).
  - IVA de operaciones (con IVA acreditable).
  - Cuotas IMSS.
  - Comparador de regímenes fiscales.
- **Wizard de negocios** — flujo de 8 pasos que recomienda el régimen fiscal óptimo según el
  perfil del contribuyente.
- **Calendario fiscal 2026** — obligaciones filtradas por año, mes, régimen y tipo de persona,
  con recordatorios por usuario.
- **Autenticación JWT** — registro, login, refresh tokens y perfil.

---

## Arquitectura

```
                 GCP Cloud Run
              ┌──────────────────┐
              │  Frontend (Nginx)│   HTML/CSS/JS vanilla
              └────────┬─────────┘
                       │ HTTPS
              ┌────────▼─────────┐
   Cloudflare │  Backend FastAPI │   API REST + RAG + Auth
    Tunnel ◄──┤   (Cloud Run o   │
              │    local Docker) │
              └───┬──────┬───┬───┘
                  │      │   │
        ┌─────────▼┐ ┌───▼──┐│┌──────────────┐
        │PostgreSQL│ │Redis ││ │  vLLM (GPU)  │  ← inferencia local
        │ (datos)  │ │(rate ││ │  + fallback  │    OpenAI / Anthropic
        └──────────┘ │limit)│  │  ChromaDB    │
                     └──────┘  └──────────────┘
```

La arquitectura híbrida es intencional: el frontend y el backend viven en la nube, pero la
inferencia del modelo se hace en una máquina local con GPU NVIDIA, expuesta vía Cloudflare
Tunnel. Ver [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) para el detalle.

### Stack

| Capa            | Tecnología                                              |
|-----------------|---------------------------------------------------------|
| Frontend        | HTML + CSS + JavaScript vanilla, servido por Nginx      |
| Backend         | FastAPI, Pydantic v2, SQLAlchemy 2, Alembic             |
| Base de datos   | PostgreSQL 16                                           |
| Cache/rate limit| Redis 7                                                 |
| RAG             | LangChain, ChromaDB, sentence-transformers              |
| LLM             | vLLM (primario, GPU) → OpenAI → Anthropic (fallbacks)   |
| Auth            | JWT (python-jose), passlib/bcrypt                       |
| Infra           | Docker Compose, GCP Cloud Run, Cloudflare Tunnel        |

---

## Estructura del proyecto

```
contadormx/
├── backend/
│   ├── app.py                 # Punto de entrada FastAPI (lifespan, CORS, routers)
│   ├── config.py              # Settings (pydantic-settings) desde .env
│   ├── routers/               # Endpoints: auth, calculators, chat, wizard, calendar, health
│   ├── schemas/               # Contratos Pydantic de request/response
│   ├── services/              # Lógica: calculadoras, RAG, LLM híbrido, wizard, calendario
│   ├── fiscal_data/           # Tablas fiscales 2026 (ISR, IMSS, IEPS, UMA, regímenes…)
│   ├── auth/                  # JWT y dependencias de autenticación
│   ├── database/              # Engine, sesión y Base declarativa
│   ├── middleware/            # Rate limiting con Redis
│   ├── alembic/               # Migraciones de base de datos
│   └── tests/                 # Pytest: unit, API y e2e
├── frontend/                  # SPA vanilla + configs Nginx (local y Cloud Run)
├── knowledge_base/            # Corpus RAG: leyes, guías SAT, reforma 2026, sociedades
├── scripts/
│   ├── deploy.sh              # Deploy completo (containers + tunnel + Cloud Run)
│   └── deploy-to-cloudrun.sh  # Deploy solo del frontend a Cloud Run
├── docker-compose.yml         # Orquestación local (postgres, redis, vllm, backend, frontend)
├── .env.example               # Plantilla de variables de entorno
└── .vault                     # Nombres de items de Vaultwarden (no contiene secretos)
```

---

## Requisitos

- Docker y Docker Compose
- GPU NVIDIA con drivers + NVIDIA Container Toolkit (para el servicio `vllm`)
- Python 3.11+ (solo si corres el backend fuera de Docker)
- `gcloud` CLI y `cloudflared` (solo para deploy a producción)

---

## Puesta en marcha (local)

1. **Configura las variables de entorno**

   ```bash
   cp .env.example .env
   ```

   Los secretos se cargan desde Vaultwarden (no se escriben a mano). Con `BW_SESSION`
   activo:

   ```bash
   eval $(bw-env "anthropic")      # ANTHROPIC_API_KEY
   eval $(bw-env "hftoken")        # HF_TOKEN
   eval $(bw-env "postgres-local") # DATABASE_URL / POSTGRES_PASSWORD
   eval $(bw-env "jwt-secrets")    # JWT_SECRET
   ```

   Si `BW_SESSION` está vacío, desbloquea el vault con `source dev-session`.
   Los items disponibles están listados en `.vault`.

2. **Levanta el stack**

   ```bash
   docker compose up -d
   ```

   Servicios y puertos:

   | Servicio  | Puerto local | Descripción                          |
   |-----------|--------------|--------------------------------------|
   | frontend  | `80`         | SPA (Nginx)                          |
   | backend   | `8000`       | API FastAPI + docs en `/docs`        |
   | vllm      | `8080`       | Servidor LLM OpenAI-compatible (GPU) |
   | postgres  | `5432`       | Base de datos                        |
   | redis     | `6379`       | Rate limiting                        |

3. **Indexa la base de conocimiento** (primera vez, para el chatbot RAG) — los servicios de
   RAG cargan el corpus de `knowledge_base/` hacia ChromaDB en `data/chroma_db`.

4. **Verifica**

   ```bash
   curl http://localhost:8000/health
   ```

> **Nota:** en `docker-compose.yml`, el backend apunta por defecto a un LLM en
> `host.docker.internal:11434` (Ollama). Para usar el servicio `vllm` incluido, ajusta
> `VLLM_API_URL`/`VLLM_MODEL_NAME` en el entorno del backend.

---

## API

Documentación interactiva (Swagger) en `http://localhost:8000/docs`.

| Método | Ruta                          | Descripción                                  |
|--------|-------------------------------|----------------------------------------------|
| GET    | `/health`                     | Estado de DB y LLM                           |
| POST   | `/auth/register`              | Registro de usuario                          |
| POST   | `/auth/login`                 | Login (devuelve access + refresh tokens)     |
| POST   | `/auth/refresh`               | Rota el refresh token                        |
| GET    | `/auth/me`                    | Perfil del usuario autenticado               |
| POST   | `/calc/isr/persona-fisica`    | Calcula ISR de persona física                |
| POST   | `/calc/iva`                   | Calcula IVA de una operación                 |
| POST   | `/calc/imss`                  | Calcula cuotas IMSS                          |
| POST   | `/calc/compare-regimes`       | Compara regímenes fiscales                   |
| GET    | `/calc/isr/tables`            | Tablas de ISR vigentes                       |
| POST   | `/chat`                       | Pregunta al chatbot fiscal (RAG)             |
| GET    | `/chat/conversations`         | Conversaciones del usuario                   |
| GET    | `/chat/history/{id}`          | Historial de una conversación                |
| POST   | `/wizard/start`               | Inicia el wizard de régimen                  |
| POST   | `/wizard/step`                | Avanza un paso del wizard                    |
| GET    | `/wizard/result/{id}`         | Recomendación final del wizard               |
| GET    | `/calendar/events`            | Eventos fiscales filtrables                  |
| GET    | `/calendar/events/{year}/{month}` | Eventos de un mes                        |
| GET    | `/calendar/upcoming`          | Próximas obligaciones                        |
| POST   | `/calendar/reminders`         | Crea un recordatorio                         |
| GET    | `/calendar/reminders`         | Lista recordatorios del usuario              |

---

## Tests

```bash
cd backend
pip install pytest pytest-asyncio pytest-cov
pytest
```

Cubre calculadoras fiscales, datos fiscales, endpoints (API) y flujos end-to-end.

---

## Deploy a producción

El deploy sigue la arquitectura híbrida: backend local expuesto por Cloudflare Tunnel,
frontend en Cloud Run.

```bash
# Deploy completo (levanta containers, abre el tunnel y despliega el frontend)
./scripts/deploy.sh

# Solo frontend a Cloud Run (requiere el backend ya expuesto)
GCP_PROJECT_ID=mi-proyecto \
BACKEND_URL=https://xxx.trycloudflare.com \
./scripts/deploy-to-cloudrun.sh
```

---

## Secretos y seguridad

- `.env` y `credentials*.json` **nunca** se commitean (ver `.gitignore`).
- Los secretos se gestionan con **Vaultwarden** self-hosted; `.vault` solo lista los
  **nombres** de los items, no sus valores.
- JWT con `algorithms` explícito, refresh tokens rotativos y `SECRET_KEY` desde entorno.
- Rate limiting con Redis en todas las rutas.

---

## Datos fiscales

Las tablas de `backend/fiscal_data/` (ISR, IMSS, IEPS, UMA, límites de deducción, definiciones
de régimen) están fijadas al ejercicio **2026** y a la reforma fiscal vigente. El corpus RAG
en `knowledge_base/` (Ley del ISR 2026, guías del SAT, cambios de la reforma, tipos de
sociedad) es la fuente de verdad del chatbot.

> Esta herramienta es informativa y no sustituye la asesoría de un contador o fiscalista
> autorizado.

---

**Última actualización:** 2026-07-01
