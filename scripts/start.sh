#!/bin/bash
# Inicia ContadorMX: containers locales + Cloudflare Tunnel.
#
# Uso:
#   ./scripts/start.sh              # Solo local (localhost:80)
#   ./scripts/start.sh --tunnel     # Local + tunnel (para Cloud Run)
#
# Si Cloud Run ya esta deployado, el tunnel lo conecta automaticamente.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TUNNEL_PID_FILE="$PROJECT_ROOT/.tunnel.pid"

echo "=== ContadorMX - Inicio ==="
echo ""

# 1. Levantar containers
echo "[1/3] Levantando containers Docker..."
docker-compose -f "$PROJECT_ROOT/docker-compose.yml" up -d postgres redis backend frontend

# 2. Esperar a que el backend este healthy
echo "[2/3] Esperando health checks..."
TRIES=0
MAX_TRIES=30
until curl -sf http://localhost:8000/health > /dev/null 2>&1; do
    TRIES=$((TRIES + 1))
    if [ $TRIES -ge $MAX_TRIES ]; then
        echo "Error: Backend no responde despues de ${MAX_TRIES}s"
        docker-compose -f "$PROJECT_ROOT/docker-compose.yml" ps
        exit 1
    fi
    sleep 1
done

# Mostrar estado
echo ""
docker-compose -f "$PROJECT_ROOT/docker-compose.yml" ps
echo ""
HEALTH=$(curl -s http://localhost:8000/health)
echo "Health: $HEALTH"
echo ""
echo "Frontend local: http://localhost"

# 3. Tunnel (opcional)
if [ "${1:-}" = "--tunnel" ]; then
    echo ""
    echo "[3/3] Iniciando Cloudflare Tunnel..."

    # Verificar cloudflared
    if ! command -v cloudflared &> /dev/null; then
        echo "Error: cloudflared no esta instalado."
        exit 1
    fi

    # Matar tunnel anterior si existe
    if [ -f "$TUNNEL_PID_FILE" ]; then
        OLD_PID=$(cat "$TUNNEL_PID_FILE")
        kill "$OLD_PID" 2>/dev/null || true
        rm -f "$TUNNEL_PID_FILE"
    fi

    # Iniciar tunnel en background
    cloudflared tunnel --url http://localhost:8000 > /tmp/contadormx-tunnel.log 2>&1 &
    TUNNEL_PID=$!
    echo "$TUNNEL_PID" > "$TUNNEL_PID_FILE"

    # Esperar a que genere la URL
    sleep 8
    TUNNEL_URL=$(grep -oP 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' /tmp/contadormx-tunnel.log 2>/dev/null | head -1)

    if [ -n "$TUNNEL_URL" ]; then
        echo ""
        echo "======================================="
        echo "Tunnel activo: $TUNNEL_URL"
        echo "Tunnel PID:    $TUNNEL_PID"
        echo "======================================="
        echo ""
        echo "Si Cloud Run necesita actualizarse con esta URL:"
        echo "  gcloud run deploy contadormx-frontend \\"
        echo "    --image gcr.io/\$(gcloud config get-value project)/contadormx-frontend \\"
        echo "    --region us-central1 \\"
        echo "    --update-env-vars \"BACKEND_URL=$TUNNEL_URL\""
    else
        echo "Aviso: No se pudo obtener la URL del tunnel."
        echo "Revisa: tail -20 /tmp/contadormx-tunnel.log"
    fi
else
    echo ""
    echo "Tip: usa './scripts/start.sh --tunnel' para exponer via Cloudflare"
fi

echo ""
echo "=== ContadorMX listo ==="
