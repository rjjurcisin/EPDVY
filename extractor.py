import re
import os
import time
import random
import logging
from typing import List, Dict, Any, Generator
import yt_dlp
import requests
import datetime
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
import whisper

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

_whisper_model = None

def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        logger.info("Cargando modelo Whisper 'base'...")
        _whisper_model = whisper.load_model("base")
    return _whisper_model

def _get_cookie_options() -> dict:
    """Devuelve las opciones de cookies para yt-dlp si el archivo configurado existe.

    Variable de entorno YT_COOKIES: ruta al archivo de cookies (formato Netscape).
    Si no está definida, se busca 'cookies.txt' en el directorio de trabajo.
    Si el archivo no existe, no se añade la opción (no rompe nada).
    Útil en VPS donde YouTube bloquea descargas desde IPs de datacenter.
    """
    cookie_path = os.environ.get("YT_COOKIES", "cookies.txt")
    if cookie_path and os.path.exists(cookie_path):
        return {"cookiefile": cookie_path}
    return {}

def obtener_transcripcion_audio(video_id: str, progress_callback=None) -> str:
    """Descarga el audio del vídeo y lo transcribe usando Whisper localmente."""
    import glob
    base_filename = f"temp_audio_{video_id}"
    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio',
        'outtmpl': f'{base_filename}.%(ext)s',
        'quiet': True,
        'no_warnings': True,
        **_get_cookie_options(),
        'js_runtimes': {'deno': {}},
    }
    
    logger.info(f"Descargando audio para fallback de transcripción ({video_id})...")
    if progress_callback:
        progress_callback(f"Descargando audio para transcripción por IA ({video_id})...")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
            
        # Find the downloaded file
        downloaded_files = glob.glob(f"{base_filename}.*")
        if not downloaded_files:
            logger.error(f"No se pudo encontrar el archivo de audio descargado para {video_id}")
            return ""
            
        audio_file = downloaded_files[0]
        logger.info(f"Audio descargado ({audio_file}). Iniciando transcripción con Whisper ({video_id})... esto puede tardar un poco.")
        if progress_callback:
            progress_callback(f"Audio descargado. Transcribiendo con Whisper ({video_id})... esto puede tardar varios minutos.")
        
        # Suppress FP16 warning on CPU
        import warnings
        warnings.filterwarnings("ignore", message="FP16 is not supported on CPU; using FP32 instead")
        
        model = get_whisper_model()
        result = model.transcribe(audio_file, language="es")
        texto = result.get("text", "").strip()
        logger.info(f"Transcripción por audio completada para {video_id}.")
        return texto
    except Exception as e:
        logger.error(f"Error en transcripción por audio (fallback) para {video_id}: {e}")
        if progress_callback:
            progress_callback(f"Error en transcripción por audio para {video_id}: {e}")
        return ""
    finally:
        for f in glob.glob(f"{base_filename}.*"):
            try:
                os.remove(f)
            except:
                pass


# Regular Expressions for Target Links
URL_PATTERNS = [
    {
        "category": "Google Doc/Sheet",
        "pattern": r"https?://docs\.google\.com/(?:document|spreadsheets|presentation|forms)/d/[a-zA-Z0-9_-]+[^\s]*",
    },
    {
        "category": "Google Drive",
        "pattern": r"https?://drive\.google\.com/(?:file/d/|drive/folders/|open\?id=)[a-zA-Z0-9_-]+[^\s]*",
    },
    {
        "category": "Notion Page",
        "pattern": r"https?://(?:[a-zA-Z0-9_-]+\.)?notion\.(?:so|site)/[a-zA-Z0-9_/-]+[^\s]*",
    },
    {
        "category": "GitHub Repo/Gist",
        "pattern": r"https?://(?:gist\.)?github\.com/[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+[^\s]*",
    },
    {
        "category": "ChatGPT Share",
        "pattern": r"https?://(?:chatgpt\.com|chat\.openai\.com)/share/[a-zA-Z0-9_-]+[^\s]*",
    },
    {
        "category": "Claude / AI Platform",
        "pattern": r"https?://(?:claude\.ai|huggingface\.co/spaces)/[a-zA-Z0-9_/-]+[^\s]*",
    },
    {
        "category": "Pastebin / Code Snippet",
        "pattern": r"https?://(?:pastebin\.com|hastebin\.com|rentry\.co)/[a-zA-Z0-9_-]+[^\s]*",
    },
    {
        "category": "PDF Document",
        "pattern": r"https?://[^\s]+?\.pdf(?:\?[^\s]*)?",
    },
    {
        "category": "Cloud Document",
        "pattern": r"https?://(?:1drv\.ms|onedrive\.live\.com|dropbox\.com)/[^\s]+",
    },
]

# Patterns for Extracting Inline Raw Prompts
PROMPT_MARKER_PATTERNS = [
    # Codeblock markdown
    r"```(?:prompt|markdown|text|json)?\s*\n([\s\S]+?)\n```",
    # Explicit headers
    r"(?:PROMPT|SYSTEM PROMPT|INSTRUCCIONES|PROMPT UTILIZADO|COPY THIS PROMPT|PROMPT DE CHATGPT|PROMPT CHATGPT|PROMPT SYSTEM|SYSTEM PROMPT DE CHATGPT):\s*\n?([^\n]+(?:\n[^\n]+){1,20})",
    # Typical AI Persona Prompts (Spanish & English)
    r"((?:Actú?a como|Quiero que actúes como|You are an expert|Your role is to|Imagine you are|Eres un experto en)[\s\S]{30,1200}?)(?=\n\n|\r\n\r\n|\Z)",
]

def clean_url(url: str) -> str:
    """Clean trailing punctuation from URLs."""
    return url.rstrip(".,;)]}'\"")

def extract_prompts_and_links(text: str, source: str) -> List[Dict[str, str]]:
    """
    Parses a text (description or comment) and returns all discovered links and prompts.
    """
    if not text:
        return []

    results = []
    found_urls = set()

    # 1. Extract Links by Category
    for item in URL_PATTERNS:
        category = item["category"]
        pattern = item["pattern"]
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            cleaned = clean_url(match)
            if cleaned not in found_urls:
                found_urls.add(cleaned)
                # Extract a surrounding context snippet (up to 120 chars)
                pos = text.find(match)
                start_snippet = max(0, pos - 40)
                end_snippet = min(len(text), pos + len(match) + 60)
                snippet = text[start_snippet:end_snippet].replace("\n", " ")

                results.append({
                    "type": "URL",
                    "category": category,
                    "content": cleaned,
                    "source": source,
                    "snippet": f"...{snippet}..."
                })

    # 2. Extract Raw Prompts
    for pattern in PROMPT_MARKER_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            prompt_text = match.strip() if isinstance(match, str) else match[0].strip()
            # Avoid duplicate or trivial matches
            if len(prompt_text) >= 20 and not any(r["content"] == prompt_text for r in results):
                # Context snippet
                snippet = prompt_text[:120].replace("\n", " ") + "..."
                results.append({
                    "type": "Raw Prompt",
                    "category": "Raw Prompt Text",
                    "content": prompt_text,
                    "source": source,
                    "snippet": snippet
                })

    return results

def normalize_channel_url(input_str: str) -> str:
    """Converts a channel handle or name into a valid YouTube channel URL."""
    input_str = input_str.strip()
    if input_str.startswith("http://") or input_str.startswith("https://"):
        return input_str
    if input_str.startswith("@"):
        return f"https://www.youtube.com/{input_str}/videos"
    if input_str.startswith("UC") and len(input_str) == 24:
        return f"https://www.youtube.com/channel/{input_str}/videos"
    return f"https://www.youtube.com/@{input_str}/videos"

def obtener_transcripcion_es(video_id: str, use_whisper: bool = False, progress_callback=None) -> str:
    if not video_id:
        return ""
    try:
        # Instanciar el objeto de la API (requerido a partir de v1.2.4)
        transcript_list = YouTubeTranscriptApi().list(video_id)
        try:
            transcript = transcript_list.find_transcript(['es'])
        except:
            transcript = transcript_list.find_transcript([t.language_code for t in transcript_list])
            transcript = transcript.translate('es')
        data = transcript.fetch()
        formatter = TextFormatter()
        return formatter.format_transcript(data)
    except Exception as e:
        if use_whisper:
            logger.warning(f"No se pudo extraer transcripción por API para {video_id}: {e}. Intentando fallback por audio...")
            if progress_callback:
                progress_callback(f"Subtítulos no disponibles para {video_id}. Intentando transcripción por audio...")
            return obtener_transcripcion_audio(video_id, progress_callback=progress_callback)
        else:
            logger.warning(f"No se pudo extraer transcripción por API para {video_id}: {e}. (IA desactivada).")
            return "No disponible (Subtítulos deshabilitados o no encontrados en YouTube)."

def generar_ficha_html(video_data: dict) -> str:
    title = video_data.get('Titulo', 'Sin título')
    channel = video_data.get('Canal', 'Desconocido')
    url = video_data.get('URL', '#')
    views = video_data.get('views', 0)
    thumbnail = video_data.get('thumbnail', '')
    desc = video_data.get('descripcion', '')
    transcript = video_data.get('transcripcion', '')
    
    html = f'''
    <div style="font-family: 'Inter', sans-serif; max-width: 800px; margin: 20px auto; padding: 20px; background: #1e1e2e; color: #fff; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
        <div style="display: flex; gap: 20px; margin-bottom: 20px; align-items: flex-start; flex-wrap: wrap;">
            <img src="{thumbnail}" alt="Miniatura" style="max-width: 250px; border-radius: 8px; object-fit: cover; flex-shrink: 0;">
            <div style="flex-grow: 1; min-width: 250px;">
                <h2 style="margin: 0 0 10px 0; color: #66b3ff; font-size: 1.4em;">{title}</h2>
                <p style="margin: 5px 0;"><strong>Canal:</strong> {channel}</p>
                <p style="margin: 5px 0;"><strong>Visualizaciones:</strong> {views}</p>
                <a href="{url}" target="_blank" style="display: inline-block; margin-top: 10px; color: #fff; background: #4CAF50; padding: 8px 16px; border-radius: 6px; text-decoration: none; font-weight: bold;">Ver en YouTube</a>
            </div>
        </div>
        <div style="background: #2a2a3c; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #a9a9b3; border-bottom: 1px solid #444; padding-bottom: 8px;">Descripción</h3>
            <div style="max-height: 150px; overflow-y: auto; font-size: 0.9em; line-height: 1.6; white-space: pre-wrap;">{desc}</div>
        </div>
        <div style="background: #2a2a3c; padding: 15px; border-radius: 8px;">
            <h3 style="margin-top: 0; color: #a9a9b3; border-bottom: 1px solid #444; padding-bottom: 8px;">Transcripción (ES)</h3>
            <div style="max-height: 300px; overflow-y: auto; font-size: 0.9em; line-height: 1.6; color: #e0e0e0; white-space: pre-wrap;">{transcript}</div>
        </div>
    </div>
    '''
    return html.replace('\n', '')

def fetch_channel_videos_and_items(
    channel_input: str,
    max_videos: int = 20,
    progress_callback = None,
    use_whisper: bool = False
) -> List[Dict[str, Any]]:
    """
    Fetches the top `max_videos` from a YouTube channel and extracts prompts/links
    from descriptions and pinned comments.
    """
    channel_url = normalize_channel_url(channel_input)
    if progress_callback:
        progress_callback(f"Iniciando análisis de canal: {channel_url}")

    all_extracted_items = []
    all_videos = []

    ydl_opts_playlist = {
        "extract_flat": "in_playlist",
        "playlistend": max_videos,
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
        **_get_cookie_options(),
    }

    try:
        # pyrefly: ignore [bad-argument-type]
        with yt_dlp.YoutubeDL(ydl_opts_playlist) as ydl:
            playlist_info = ydl.extract_info(channel_url, download=False)
    except Exception as e:
        logger.error(f"Error extraction channel {channel_url}: {e}")
        if progress_callback:
            progress_callback(f"Error al obtener canal {channel_input}: {str(e)}")
        return []

    if not playlist_info:
        if progress_callback:
            progress_callback(f"No se pudo obtener información del canal {channel_input}")
        return []

    entries = playlist_info.get("entries") or []
    channel_title = playlist_info.get("channel") or playlist_info.get("uploader") or playlist_info.get("title") or channel_input

    # Filter out None entries
    video_entries = [e for e in entries if e]
    total_videos = len(video_entries)
    
    if progress_callback:
        progress_callback(f"Encontrados {total_videos} vídeos recientes para {channel_title}")

    # Process each video individually
    ydl_opts_video = {
        "quiet": True,
        "no_warnings": True,
        "getcomments": True,
        "max_comments": 10,  # Pinned comment is usually in top comments
        "skip_download": True,
        "ignoreerrors": True,
        **_get_cookie_options(),
    }

    for idx, video in enumerate(video_entries, 1):
        video_id = video.get("id") or video.get("url")
        video_url = video.get("url") or f"https://www.youtube.com/watch?v={video_id}"
        video_title = video.get("title", "Sin Título")

        if not video_id:
            continue

        if idx > 1:
            sleep_time = random.uniform(1.5, 3.5)
            if progress_callback:
                progress_callback(f"Pausa de seguridad de {sleep_time:.1f}s para evitar bloqueos...")
            time.sleep(sleep_time)

        if progress_callback:
            # pyrefly: ignore [unsupported-operation]
            progress_callback(f"[{idx}/{total_videos}] Analizando vídeo: '{video_title[:45]}...'")

        video_details = {}
        try:
            # pyrefly: ignore [bad-argument-type]
            with yt_dlp.YoutubeDL(ydl_opts_video) as ydl_vid:
                video_details = ydl_vid.extract_info(video_url, download=False) or {}
        except Exception as e:
            logger.warning(f"Error parsing video {video_url}: {e}")
            video_details = video

        description = video_details.get("description", "")
        upload_date = video_details.get("upload_date", "")
        if upload_date and len(upload_date) == 8:
            upload_date = f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}"

        # 1. Analyze Description
        # pyrefly: ignore [bad-argument-type]
        desc_items = extract_prompts_and_links(description, "Descripción")

        # 2. Analyze Comments (Find pinned comment if any)
        comments = video_details.get("comments") or []
        pinned_comment_text = ""
        for comm in comments:
            if comm.get("is_pinned") or comm.get("pinned"):
                pinned_comment_text = comm.get("text", "")
                break
        
        # If no explicit pinned tag found, check top comment
        if not pinned_comment_text and comments:
            # Check first comment if it has links or prompts
            first_comm_text = comments[0].get("text", "")
            if first_comm_text:
                pinned_comment_text = first_comm_text

        comment_items = []
        if pinned_comment_text:
            comment_items = extract_prompts_and_links(pinned_comment_text, "Comentario Fijado")

        combined_found = desc_items + comment_items
        
        # Obtener transcripción
        transcripcion_texto = obtener_transcripcion_es(video_id, use_whisper=use_whisper, progress_callback=progress_callback)
        
        # Preparar metadatos base para la ficha
        temp_metadata = {
            "Canal": channel_title,
            "URL": video_url,
            "Titulo": video_title,
            "views": video_details.get("view_count", 0),
            "thumbnail": video_details.get("thumbnail", ""),
            "descripcion": description or "",
            "transcripcion": transcripcion_texto
        }
        ficha_html = generar_ficha_html(temp_metadata)

        for item in combined_found:
            record = {
                "channel_name": channel_title,
                "video_title": video_title,
                "video_url": video_url,
                "upload_date": upload_date or "N/A",
                "description": description or "",
                "pinned_comment": pinned_comment_text or "",
                "source": item["source"],
                "category": item["category"],
                "type": item["type"],
                "content": item["content"],
                "snippet": item["snippet"],
                "videoId": video_id,
                "plist": video_details.get("playlist_id", ""),
                "views": video_details.get("view_count", 0),
                "thumbnail": video_details.get("thumbnail", ""),
                "Ficha": ficha_html,
                "transcripcion": transcripcion_texto,
                "ultimaActualizacion": datetime.datetime.utcnow().isoformat() + "Z",
                "estado": "alta"
            }
            all_extracted_items.append(record)

        # 3. Recolectar metadatos del vídeo para la BBDD
        video_metadata = {
            "videoId": video_id,
            "plist": video_details.get("playlist_id", ""),
            "Canal": channel_title,
            "URL": video_url,
            "Titulo": video_title,
            "views": video_details.get("view_count", 0),
            "thumbnail": video_details.get("thumbnail", ""),
            "publishedAt": upload_date or "N/A",
            "descripcion": description or "",
            "transcripcion": transcripcion_texto,
            "Ficha": ficha_html,
            "ultimaActualizacion": datetime.datetime.utcnow().isoformat() + "Z",
            "estado": "alta"
        }
        all_videos.append(video_metadata)

    if progress_callback:
        progress_callback(f"Finalizado análisis de {channel_title}. {len(all_extracted_items)} elementos encontrados.")

    # pyrefly: ignore [bad-return]
    return {"items": all_extracted_items, "videos": all_videos}

if __name__ == "__main__":
    # Quick sanity test
    test_items = fetch_channel_videos_and_items("@DotCSV", max_videos=2, progress_callback=print)
    print(f"Total extracted test items: {len(test_items)}")
