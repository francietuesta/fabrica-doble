Write-Host "=== INICIANDO FABRICA DOBLE (ECOMMERCE + VIDEOS VIRALES) ===" -ForegroundColor Cyan

python fabrica_ecommerce\scripts\investigar_trends.py PE,US
python fabrica_ecommerce\scripts\validar_proveedor.py

Write-Host "Generando tiendas y SEO con OpenCode (DeepSeek)..." -ForegroundColor Yellow
opencode run "Sigue exactamente las instrucciones de fabrica_ecommerce/prompt_tienda.md"

Write-Host "Generando guiones virales con OpenCode (DeepSeek)..." -ForegroundColor Yellow
opencode run "Sigue exactamente las instrucciones de fabrica_videos/prompt_videos.md"

python fabrica_videos\scripts\render_videos.py

Write-Host "=== CORRIDA COMPLETADA ===" -ForegroundColor Green
