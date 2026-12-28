import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CONFIG_DIR = ROOT / "config"

def leer_json(ruta: Path, defecto):
    if not ruta.exists():
        return defecto
    return json.loads(ruta.read_text(encoding="utf-8-sig"))

def main():
    trends = leer_json(DATA_DIR / "trends_crudos.json", [])
    paises_cfg = leer_json(CONFIG_DIR / "paises.json", {})
    aprobados_actuales = leer_json(DATA_DIR / "productos_aprobados.json", [])

    if not isinstance(aprobados_actuales, list):
        aprobados_actuales = []

    ya_aprobados = {(item.get("slug"), item.get("pais")) for item in aprobados_actuales}
    nuevos_aprobados = []

    for item in trends:
        slug = item.get("slug")
        pais = str(item.get("pais", "PE")).upper()
        if (slug, pais) in ya_aprobados:
            continue

        costo_usd = float(item.get("costo_usd", 0))
        precio = float(item.get("precio_sugerido", 0))
        # Conversion aproximada PEN -> USD (3.75) para validar margen real
        precio_usd = precio / 3.75 if pais == "PE" else precio

        if precio_usd <= 0 or costo_usd <= 0:
            continue

        margen = (precio_usd - costo_usd) / precio_usd
        if margen >= 0.45:
            cfg = paises_cfg.get(pais, {})
            aprobado = {
                "slug": slug,
                "pais": pais,
                "nombre": item.get("nombre"),
                "categoria": item.get("categoria"),
                "costo_usd": round(costo_usd, 2),
                "precio": round(precio, 2),
                "moneda": cfg.get("moneda", "PEN" if pais == "PE" else "USD"),
                "simbolo": cfg.get("simbolo", "S/" if pais == "PE" else "$"),
                "margen_pct": round(margen * 100, 1),
                "aprobado_en": datetime.now(timezone.utc).isoformat()
            }
            aprobados_actuales.append(aprobado)
            nuevos_aprobados.append(aprobado)
            ya_aprobados.add((slug, pais))

    (DATA_DIR / "productos_aprobados.json").write_text(
        json.dumps(aprobados_actuales, indent=2, ensure_ascii=False),
        encoding="utf-8-sig"
    )
    print(f"[OK] {len(nuevos_aprobados)} productos nuevos aprobados (total en catalogo: {len(aprobados_actuales)})")

if __name__ == "__main__":
    main()

