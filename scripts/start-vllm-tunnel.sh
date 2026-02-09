#!/bin/bash
# Inicia vLLM local con GPU y expone via Cloudflare Tunnel
# Uso: ./scripts/start-vllm-tunnel.sh

set -e

echo "Iniciando vLLM con GPU..."
docker compose up -d vllm

echo "Esperando a que vLLM cargue el modelo..."
until curl -sf http://localhost:8080/health > /dev/null 2>&1; do
    echo "  vLLM aun no esta listo, reintentando en 10s..."
    sleep 10
done

echo "vLLM esta listo!"
curl -s http://localhost:8080/v1/models | python3 -m json.tool

echo ""
echo "Iniciando Cloudflare Tunnel..."
echo "La URL del tunnel aparecera abajo. Usala como VLLM_API_URL en Cloud Run."
echo "---"
cloudflared tunnel --url http://localhost:8080
