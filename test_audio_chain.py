# -*- coding: utf-8 -*-
"""Prueba rápida de la cadena de transcripción por audio:
1) yt-dlp descarga bestaudio
2) ffmpeg recorta 60 segundos
3) Whisper (base) transcribe el fragmento
"""
import os
import sys
import time
import glob
import subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

VIDEO_ID = "d20O9bb6kjw"
t0 = time.time()


def log(msg):
    print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)


# 1) Descargar audio
try:
    import yt_dlp
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": f"temp_test_{VIDEO_ID}.%(ext)s",
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([f"https://www.youtube.com/watch?v={VIDEO_ID}"])
    files = glob.glob(f"temp_test_{VIDEO_ID}.*")
    if not files:
        log("FALLO: no se descargó ningún archivo de audio")
        sys.exit(1)
    log(f"descarga OK: {files}")
except Exception as e:
    log(f"FALLO en descarga: {type(e).__name__}: {e}")
    sys.exit(1)

audio = files[0]

# 2) Recortar 60s
try:
    short = f"temp_test_{VIDEO_ID}_60s.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-i", audio, "-t", "60", "-vn", short],
        check=True, capture_output=True,
    )
    log(f"ffmpeg trim OK -> {short}")
except Exception as e:
    log(f"FALLO en ffmpeg: {type(e).__name__}: {e}")
    sys.exit(1)

# 3) Whisper
try:
    import whisper
    model = whisper.load_model("base")
    res = model.transcribe(short, language="es")
    texto = (res.get("text") or "").strip()
    log(f"WHISPER OK ({len(texto)} chars): {texto[:150]!r}")
except Exception as e:
    log(f"FALLO en whisper: {type(e).__name__}: {e}")
    sys.exit(1)

# Limpieza
for f in glob.glob(f"temp_test_{VIDEO_ID}.*"):
    try:
        os.remove(f)
    except OSError:
        pass
log("Prueba completada con éxito")
