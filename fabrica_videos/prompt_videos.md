Eres el motor de la Fábrica 2 (Videos Virales Multi-País).
Lee `config/paises.json`, `config/proxies.json` y `data/productos_aprobados.json`.

Por cada producto aprobado:
1. Redacta 3 variantes de guion para video vertical corto (TikTok / Instagram Reels / Shorts) de 15 a 22 segundos, 100% en el idioma y tono del país destino:
   - Variante 1: Gancho de dolor / problema cotidiano.
   - Variante 2: Demostración rápida / antes y después.
   - Variante 3: Curiosidad / "3 razones por las que todos en [País] lo están usando".
2. Cada guion debe tener:
   - `gancho_3s`: frase exacta para los primeros 3 segundos.
   - `locucion_completa`: texto limpio listo para leer con Edge-TTS (sin emojis ni acotaciones entre paréntesis).
   - `escenas`: lista de 3 a 4 tomas visuales sugeridas (de 4-5 segundos cada una).
   - `cta_comentario`: palabra clave para comentar y recibir el link de la tienda (`/<pais>/<slug>.html`).
   - `caption_seo`: descripción corta con 4 hashtags relevantes para ese país.
3. Guarda todo el resultado estructurado dentro de `data/cola_videos.json` incluyendo qué `voz_tts` usar y si el país requiere proxy según `config/proxies.json`.
