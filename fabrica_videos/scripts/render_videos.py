import asyncio
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CONFIG_DIR = ROOT / "config"
OUT_DIR = ROOT / "fabrica_videos" / "salida"

def leer_json(ruta: Path, defecto):
    if not ruta.exists():
        return defecto
    return json.loads(ruta.read_text(encoding="utf-8-sig"))

def limpiar_texto(texto: str) -> str:
    texto = texto or ""
    texto = re.sub(r"[*_`#>-]+", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

def escapar_ffmpeg(texto: str) -> str:
    texto = limpiar_texto(texto)
    texto = texto.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    return texto[:90]

def buscar_fuente() -> str | None:
    candidatos = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidatos:
        if os.path.exists(c):
            return c.replace("\\", "/").replace(":", "\\:")
    return None

async def generar_audio_y_subtitulos(texto: str, voz: str, ruta_mp3: Path, ruta_srt: Path):
    ruta_mp3.parent.mkdir(parents=True, exist_ok=True)
    comunicador = edge_tts.Communicate(texto, voz)
    submaker = edge_tts.SubMaker()

    with open(ruta_mp3, "wb") as f:
        async for chunk in comunicador.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    srt_contenido = submaker.get_srt()
    if not srt_contenido.strip():
        srt_contenido = f"1\n00:00:00,000 --> 00:00:08,000\n{texto}\n"
    ruta_srt.write_text(srt_contenido, encoding="utf-8")

def generar_mp4(ruta_mp3: Path, ruta_srt: Path, ruta_mp4: Path, gancho: str):
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return False, "ffmpeg no encontrado"

    ruta_mp4.parent.mkdir(parents=True, exist_ok=True)
    g_esc = escapar_ffmpeg(gancho)
    fuente = buscar_fuente()
    font_opt = f"fontfile='{fuente}':" if fuente else ""

    # Ruta SRT escapada para el filtro subtitles de FFmpeg en Windows/Linux
    srt_esc = str(ruta_srt.resolve()).replace("\\", "/").replace(":", "\\:")

    filtro = (
        f"drawbox=x=0:y=0:w=1080:h=1920:color=0x0b1120@1:t=fill,"
        f"drawbox=x=60:y=180:w=960:h=220:color=0x0284c7@0.25:t=fill,"
        f"drawtext={font_opt}text='{g_esc}':fontcolor=0x38bdf8:fontsize=44:x=(w-text_w)/2:y=265,"
        f"subtitles='{srt_esc}':force_style='Alignment=10,FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=3,Outline=2,Shadow=1,MarginV=120'"
    )

    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "lavfi",
        "-i", "color=c=0x0b1120:s=1080x1920:r=24",
        "-i", str(ruta_mp3),
        "-vf", filtro,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        str(ruta_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return False, res.stderr.strip()[-250:]
    return True, "OK"

async def main():
    cola = leer_json(DATA_DIR / "cola_videos.json", [])
    paises = leer_json(CONFIG_DIR / "paises.json", {})
    proxies = leer_json(CONFIG_DIR / "proxies.json", {})

    if not isinstance(cola, list) or not cola:
        print("[AVISO] cola_videos.json esta vacia")
        return

    contador = 0
    for item in cola:
        pais = str(item.get("pais", "PE")).upper()
        slug = str(item.get("slug", "producto"))
        cfg_pais = paises.get(pais, {})
        voz = item.get("voz_tts") or item.get("voz") or cfg_pais.get("voz_tts") or ("es-PE-CamilaNeural" if pais == "PE" else "en-US-JennyNeural")
        proxy = proxies.get(pais)

        # Soporta tanto estructura con lista 'variantes' como estructura plana
        variantes = item.get("variantes") if isinstance(item.get("variantes"), list) else [item]

        for v_idx, var in enumerate(variantes, start=1):
            contador += 1
            etiqueta = var.get("variante") or f"v{v_idx}"
            guion = limpiar_texto(var.get("locucion_completa") or var.get("guion") or var.get("gancho_3s") or f"Descubre {slug}")
            gancho = var.get("gancho_3s") or var.get("gancho") or slug

            base_nombre = f"{contador:02d}_{slug}_{etiqueta}"
            ruta_mp3 = OUT_DIR / pais / f"{base_nombre}.mp3"
            ruta_srt = OUT_DIR / pais / f"{base_nombre}.srt"
            ruta_mp4 = OUT_DIR / pais / f"{base_nombre}.mp4"

            await generar_audio_y_subtitulos(guion, voz, ruta_mp3, ruta_srt)
            ok_mp4, estado_mp4 = generar_mp4(ruta_mp3, ruta_srt, ruta_mp4, gancho)

            print(f"[OK] {pais} | {base_nombre}.mp4 (voz: {voz}, proxy: {proxy or 'DIRECTO'}) | Estado: {estado_mp4}")

if __name__ == "__main__":
    asyncio.run(main())
