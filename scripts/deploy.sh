#!/bin/bash
# Deploy completo: levanta containers, tunnel y deploya a Cloud Run.
#
# Uso:
#   ./scripts/deploy.sh
#
# Variables opcionales:
#   GCP_PROJECT_ID  - (default: proyecto activo en gcloud)
#   GCP_REGION      - (default: us-central1)
#   BACKEND_PORT    - (default: 8000)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TUNNEL_PID_FILE="$PROJECT_ROOT/.tunnel.pid"
TUNNEL_LOG="/tmp/contadormx-tunnel.log"

PROJECT_ID=${GCP_PROJECT_ID:-$(gcloud config get-value project 2>/dev/null)}
REGION=${GCP_REGION:-us-central1}
BACKEND_PORT=${BACKEND_PORT:-8000}
SERVICE_NAME=contadormx-frontend
IMAGE="gcr.io/$PROJECT_ID/$SERVICE_NAME"

echo "=== ContadorMX - Deploy Completo ==="
echo "Proyecto: $PROJECT_ID"
echo "Region:   $REGION"
echo "====================================="
echo ""

# 1. Levantar containers
echo "[1/5] Levantando containers..."
docker-compose -f "$PROJECT_ROOT/docker-compose.yml" up -d postgres redis backend frontend

# 2. Esperar backend healthy
echo "[2/5] Esperando backend..."
TRIES=0
until curl -sf "http://localhost:$BACKEND_PORT/health" > /dev/null 2>&1; do
    TRIES=$((TRIES + 1))
    if [ $TRIES -ge 30 ]; then
        echo "Error: Backend no responde."
        exit 1
    fi
    sleep 1
done
echo "  Backend healthy."

# 3. Levantar tunnel
echo "[3/5] Iniciando Cloudflare Tunnel..."

# Matar tunnel anterior
if [ -f "$TUNNEL_PID_FILE" ]; then
    kill "$(cat "$TUNNEL_PID_FILE")" 2>/dev/null || true
    rm -f "$TUNNEL_PID_FILE"
fi
pkill -f "cloudflared tunnel" 2>/dev/null || true
sleep 2
rm -f "$TUNNEL_LOG"

nohup cloudflared tunnel --url "http://localhost:$BACKEND_PORT" > "$TUNNEL_LOG" 2>&1 &
echo $! > "$TUNNEL_PID_FILE"

# Esperar URL (max 30s)
TUNNEL_URL=""
for i in $(seq 1 30); do
    TUNNEL_URL=$(grep -oP 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' "$TUNNEL_LOG" 2>/dev/null | head -1)
    if [ -n "$TUNNEL_URL" ]; then
        break
    fi
    sleep 1
done

if [ -z "$TUNNEL_URL" ]; then
    echo "Error: No se pudo obtener la URL del tunnel."
    echo "Log: tail -20 $TUNNEL_LOG"
    exit 1
fi

echo "  Tunnel: $TUNNEL_URL"

# Verificar tunnel conecta al backend
sleep 3
if ! curl -sf "$TUNNEL_URL/health" > /dev/null 2>&1; then
    echo "  Esperando propagacion..."
    sleep 10
fi

if ! curl -sf "$TUNNEL_URL/health" > /dev/null 2>&1; then
    echo "Error: Tunnel no conecta al backend."
    exit 1
fi
echo "  Tunnel verificado."

# 4. Build y push imagen
echo "[4/5] Build + push imagen..."
docker build -f "$PROJECT_ROOT/frontend/Dockerfile.cloudrun" \
    -t "$IMAGE" "$PROJECT_ROOT/frontend" --quiet
docker push "$IMAGE" --quiet 2>/dev/null || docker push "$IMAGE"

# 5. Deploy a Cloud Run
echo "[5/5] Deploying a Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
    --image "$IMAGE" \
    --region "$REGION" \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --set-env-vars "BACKEND_URL=$TUNNEL_URL" \
    --memory 256Mi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 3 \
    --project "$PROJECT_ID" \
    --quiet

SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" \
    --region "$REGION" --project "$PROJECT_ID" \
    --format="value(status.url)")

echo ""
echo "====================================="
echo "ContadorMX deployado exitosamente"
echo ""
echo "  Cloud Run:  $SERVICE_URL"
echo "  Local:      http://localhost"
echo "  Tunnel:     $TUNNEL_URL"
echo "  Tunnel PID: $(cat "$TUNNEL_PID_FILE")"
echo "====================================="
