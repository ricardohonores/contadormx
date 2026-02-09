#!/bin/bash
# Expone el backend local de ContadorMX via Cloudflare Tunnel.
#
# Prerequisitos:
#   - cloudflared instalado (https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)
#   - Backend corriendo en localhost:8000
#
# Uso:
#   ./scripts/start-tunnel.sh
#
# La URL generada (https://xxx-yyy-zzz.trycloudflare.com) se usa como
# BACKEND_URL al deployar el frontend a Cloud Run.

set -euo pipefail

BACKEND_PORT=${BACKEND_PORT:-8000}
BACKEND_URL="http://localhost:$BACKEND_PORT"

echo "=== ContadorMX - Cloudflare Tunnel ==="
echo ""

# Verificar que cloudflared esta instalado
if ! command -v cloudflared &> /dev/null; then
    echo "Error: cloudflared no esta instalado."
    echo ""
    echo "Instalar con:"
    echo "  curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o cloudflared"
    echo "  chmod +x cloudflared"
    echo "  sudo mv cloudflared /usr/local/bin/"
    exit 1
fi

# Verificar que el backend esta corriendo
if ! curl -sf "$BACKEND_URL/health" > /dev/null 2>&1; then
    echo "Aviso: El backend no responde en $BACKEND_URL/health"
    echo "Asegurate de que los servicios estan corriendo:"
    echo "  cd $(dirname "$0")/.. && docker-compose up -d postgres redis backend"
    echo ""
    echo "Esperando al backend..."
    until curl -sf "$BACKEND_URL/health" > /dev/null 2>&1; do
        sleep 2
    done
    echo "Backend listo."
fi

echo "Iniciando tunnel hacia $BACKEND_URL..."
echo "Copia la URL generada y usala como BACKEND_URL en el deploy."
echo ""
echo "======================================="
echo ""

cloudflared tunnel --url "$BACKEND_URL"
