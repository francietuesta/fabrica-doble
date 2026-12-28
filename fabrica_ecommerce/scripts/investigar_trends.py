import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"

CATALOGO_BASE = [
    {"slug": "mini-licuadora-portatil-usb", "nombre_pe": "Mini Licuadora Portatil USB Recargable", "nombre_us": "Portable USB Rechargeable Mini Blender", "categoria": "Hogar y Cocina", "costo_usd": 6.5, "precio_pe_pen": 59.0, "precio_us_usd": 29.99},
    {"slug": "lampara-sensor-movimiento-led", "nombre_pe": "Lampara LED Inalambrica con Sensor de Movimiento", "nombre_us": "Wireless Motion Sensor LED Night Light", "categoria": "Hogar Inteligente", "costo_usd": 4.2, "precio_pe_pen": 39.0, "precio_us_usd": 19.99},
    {"slug": "proyector-galaxia-estrellas-wifi", "nombre_pe": "Proyector Galaxia LED con Control Remoto", "nombre_us": "Star Galaxy LED Projector with Remote", "categoria": "Decoracion y Estilo", "costo_usd": 8.0, "precio_pe_pen": 79.0, "precio_us_usd": 34.99},
    {"slug": "limpiador-facial-silicona-sonico", "nombre_pe": "Cepillo Limpiador Facial de Silicona Sonico", "nombre_us": "Sonic Silicone Facial Cleansing Brush", "categoria": "Cuidado Personal", "costo_usd": 3.8, "precio_pe_pen": 35.0, "precio_us_usd": 17.99},
    {"slug": "aspiradora-inalambrica-auto-escritorio", "nombre_pe": "Mini Aspiradora Inalambrica Portatil para Auto y Escritorio", "nombre_us": "Cordless Handheld Mini Vacuum for Car & Desk", "categoria": "Automotor y Oficina", "costo_usd": 7.5, "precio_pe_pen": 69.0, "precio_us_usd": 32.99},
    {"slug": "faja-correctora-postura-ergonomica", "nombre_pe": "Corrector de Postura Ergonomico Transpirable", "nombre_us": "Breathable Ergonomic Posture Corrector", "categoria": "Salud y Bienestar", "costo_usd": 4.5, "precio_pe_pen": 45.0, "precio_us_usd": 22.99},
    {"slug": "sellador-bolsas-termico-usb", "nombre_pe": "Mini Sellador Termico de Bolsas Recargable", "nombre_us": "Rechargeable Mini Bag Heat Sealer", "categoria": "Cocina Practica", "costo_usd": 2.9, "precio_pe_pen": 29.0, "precio_us_usd": 15.99},
    {"slug": "soporte-celular-magnetico-360", "nombre_pe": "Soporte Magnetico Rotatorio 360 para Celular", "nombre_us": "360 Rotating Magnetic Phone Mount", "categoria": "Accesorios Tech", "costo_usd": 3.5, "precio_pe_pen": 35.0, "precio_us_usd": 18.99},
]

def slugify(texto: str) -> str:
    texto = texto.lower().strip()
    texto = re.sub(r"[^a-z0-9]+", "-", texto)
    return texto.strip("-")[:50]

def obtener_trends_google(pais: str) -> list[str]:
    geo = "PE" if pais == "PE" else "US"
    url = f"https://trends.google.com/trending/rss?geo={geo}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        titulos = []
        for item in root.findall(".//item/title"):
            if item.text and item.text.strip():
                titulos.append(item.text.strip())
        return titulos[:5]
    except Exception:
        return []

def main():
    paises_arg = sys.argv[1] if len(sys.argv) > 1 else "PE,US"
    paises = [p.strip().upper() for p in paises_arg.split(",") if p.strip()]
    limite = int(sys.argv[2]) if len(sys.argv) > 2 else 2

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    historial_path = DATA_DIR / "historial_productos.json"
    trends_path = DATA_DIR / "trends_crudos.json"

    historial = []
    if historial_path.exists():
        try:
            historial = json.loads(historial_path.read_text(encoding="utf-8-sig"))
        except Exception:
            historial = []

    vistos = set(historial)
    nuevos = [item for item in CATALOGO_BASE if item["slug"] not in vistos]
    if not nuevos:
        vistos = set()
        nuevos = list(CATALOGO_BASE)

    seleccionados = nuevos[:limite]
    salida = []
    ahora = datetime.now(timezone.utc).isoformat()

    for pais in paises:
        trends_vivo = obtener_trends_google(pais)
        for prod in seleccionados:
            salida.append({
                "slug": prod["slug"],
                "pais": pais,
                "nombre": prod["nombre_pe"] if pais == "PE" else prod["nombre_us"],
                "categoria": prod["categoria"],
                "costo_usd": prod["costo_usd"],
                "precio_sugerido": prod["precio_pe_pen"] if pais == "PE" else prod["precio_us_usd"],
                "trends_pais_vivo": trends_vivo,
                "detectado_en": ahora,
            })

    for prod in seleccionados:
        vistos.add(prod["slug"])

    trends_path.write_text(json.dumps(salida, indent=2, ensure_ascii=False), encoding="utf-8")
    historial_path.write_text(json.dumps(sorted(vistos), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] {len(seleccionados)} productos x {len(paises)} paises guardados en data/trends_crudos.json (con senal de Google Trends)")

if __name__ == "__main__":
    main()
