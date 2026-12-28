#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "=== [$(date -u +"%Y-%m-%dT%H:%M:%SZ")] INICIANDO FABRICA DOBLE ==="

python3 fabrica_ecommerce/scripts/investigar_trends.py PE,US 2
python3 fabrica_ecommerce/scripts/validar_proveedor.py || true

if command -v opencode >/dev/null 2>&1; then
  opencode run "Sigue exactamente las instrucciones de fabrica_ecommerce/prompt_tienda.md"
  opencode run "Sigue exactamente las instrucciones de fabrica_videos/prompt_videos.md"
fi

python3 fabrica_videos/scripts/render_videos.py

echo "=== [$(date -u +"%Y-%m-%dT%H:%M:%SZ")] CORRIDA COMPLETADA ==="
