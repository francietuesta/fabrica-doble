Eres el motor de la Fábrica 1 (Tiendas E-commerce Multi-País).
Lee los archivos `config/paises.json` y `data/productos_aprobados.json`.

Por cada producto aprobado:
1. Toma la configuración exacta de su país (`idioma`, `moneda`, `simbolo`, `envio`, `tono`).
2. Crea una página HTML completa, moderna, responsiva y de alta conversión en:
   `fabrica_ecommerce/web/src/pages/<pais_en_minusculas>/<slug>.html`
3. La página DEBE incluir:
   - Etiquetas `<title>`, `<meta name="description">`, `<link rel="alternate" hreflang="...">` y datos estructurados JSON-LD de tipo `Product` y `FAQPage` optimizados para SEO en ese país.
   - Titular principal enfocado en el problema que resuelve, precio actual y precio anterior en la moneda local, lista de beneficios, comparativa rápida frente a alternativas tradicionales, 3 reseñas realistas con nombres comunes de ese país, sección de preguntas frecuentes (FAQ) y un botón destacado de compra enlazado a `url_compra`.
   - Estilo limpio tipo SaaS/e-commerce moderno (CSS integrado o limpio, rápido de cargar, pensado para móvil).
4. Al terminar, muestra un resumen de los archivos creados.
