#!/bin/bash
# Deploy del frontend de ContadorMX a GCP Cloud Run.
#
# Prerequisitos:
#   - gcloud CLI instalado y autenticado (gcloud auth login)
#   - Proyecto GCP con billing habilitado
#   - Cloud Run API habilitada (gcloud services enable run.googleapis.com)
#   - Container Registry API habilitada (gcloud services enable containerregistry.googleapis.com)
#
# Uso:
#   GCP_PROJECT_ID=my-project BACKEND_URL=https://xxx.trycloudflare.com ./scripts/deploy-to-cloudrun.sh
#
# Variables de entorno:
#   GCP_PROJECT_ID  - (requerido) ID del proyecto en GCP
#   BACKEND_URL     - (requerido) URL del Cloudflare Tunnel que expone el backend
#   GCP_REGION      - (opcional)  Region de Cloud Run (default: us-central1)

set -euo pipefail

PROJECT_ID=${GCP_PROJECT_ID:?"Error: Set GCP_PROJECT_ID environment variable"}
BACKEND_URL=${BACKEND_URL:?"Error: Set BACKEND_URL environment variable (Cloudflare tunnel URL)"}
REGION=${GCP_REGION:-us-central1}
SERVICE_NAME=contadormx-frontend

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=== ContadorMX - Deploy a Cloud Run ==="
echo "Proyecto:    $PROJECT_ID"
echo "Region:      $REGION"
echo "Backend URL: $BACKEND_URL"
echo "======================================="
echo ""

IMAGE="gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Configurar Docker para autenticarse con GCR
gcloud auth configure-docker --quiet 2>/dev/null

# Build local con Dockerfile.cloudrun y push a GCR
echo "[1/3] Building imagen..."
docker build -f "$PROJECT_ROOT/frontend/Dockerfile.cloudrun" \
  -t "$IMAGE" \
  "$PROJECT_ROOT/frontend"

echo "[1.5/3] Pushing imagen a GCR..."
docker push "$IMAGE"

echo ""
echo "[2/3] Deploying a Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
  --image "gcr.io/$PROJECT_ID/$SERVICE_NAME" \
  --region "$REGION" \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars "BACKEND_URL=$BACKEND_URL" \
  --memory 256Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 3 \
  --project "$PROJECT_ID"

echo ""
echo "[3/3] Deploy completado."
echo ""

# Obtener y mostrar la URL del servicio
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" \
  --region "$REGION" \
  --project "$PROJECT_ID" \
  --format="value(status.url)")

echo "=== ContadorMX esta disponible en: ==="
echo "$SERVICE_URL"
echo "======================================="
