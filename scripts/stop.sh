#!/bin/bash
# Detiene ContadorMX: tunnel + containers + (opcional) Cloud Run.
#
# Uso:
#   ./scripts/stop.sh              # Detiene tunnel + containers
#   ./scripts/stop.sh --cloud      # Tambien pausa Cloud Run (0 instancias)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TUNNEL_PID_FILE="$PROJECT_ROOT/.tunnel.pid"

echo "=== ContadorMX - Shutdown ==="
echo ""

# 1. Detener Cloudflare Tunnel
echo "[1/3] Deteniendo Cloudflare Tunnel..."
if [ -f "$TUNNEL_PID_FILE" ]; then
    TUNNEL_PID=$(cat "$TUNNEL_PID_FILE")
    if kill "$TUNNEL_PID" 2>/dev/null; then
        echo "  Tunnel (PID $TUNNEL_PID) detenido."
    else
        echo "  Tunnel (PID $TUNNEL_PID) ya no estaba corriendo."
    fi
    rm -f "$TUNNEL_PID_FILE"
else
    # Buscar cualquier proceso cloudflared
    PIDS=$(pgrep -f "cloudflared tunnel" 2>/dev/null || true)
    if [ -n "$PIDS" ]; then
        kill $PIDS 2>/dev/null || true
        echo "  Tunnel(s) detenido(s): $PIDS"
    else
        echo "  No hay tunnel activo."
    fi
fi

# 2. Detener containers
echo "[2/3] Deteniendo containers Docker..."
docker-compose -f "$PROJECT_ROOT/docker-compose.yml" down
echo "  Containers detenidos."

# 3. Cloud Run (opcional)
if [ "${1:-}" = "--cloud" ]; then
    echo "[3/3] Eliminando servicio Cloud Run..."

    PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
    REGION=${GCP_REGION:-us-central1}

    if [ -n "$PROJECT_ID" ]; then
        gcloud run services delete contadormx-frontend \
            --region "$REGION" \
            --project "$PROJECT_ID" \
            --quiet 2>&1 && \
        echo "  Cloud Run eliminado. Para re-deployar: ./scripts/deploy-to-cloudrun.sh" || \
        echo "  Aviso: No se pudo eliminar Cloud Run (puede que no exista)."
    else
        echo "  Aviso: No hay proyecto GCP configurado. Salta Cloud Run."
    fi
else
    echo "[3/3] Cloud Run: sin cambios (usa --cloud para eliminar)"
    echo "  Nota: Cloud Run con min-instances=0 no genera costos sin trafico."
fi

echo ""
echo "=== ContadorMX detenido ==="
