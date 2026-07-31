import os
import uuid
import json
import threading
import queue
from typing import Dict, Any
from flask import Flask, request, jsonify, send_file, Response, send_from_directory
from extractor import fetch_channel_videos_and_items
from exporter import export_to_csv, export_to_xlsx, export_videos_to_csv

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=os.path.join(_BASE_DIR, "static"), static_url_path="")

# Temporary storage for active extraction tasks
# task_id -> { "status": "running"|"completed"|"failed", "logs": [...], "results": [...], "progress": 0, "channels": [...] }
TASKS: Dict[str, Dict[str, Any]] = {}
TASK_QUEUES: Dict[str, queue.Queue] = {}

EXPORT_DIR = os.path.join(_BASE_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")

@app.route("/api/analyze", methods=["POST"])
def start_analysis():
    data = request.json or {}
    channels_raw = data.get("channels", "")
    max_videos = int(data.get("max_videos", 20))
    use_whisper = bool(data.get("use_whisper", False))

    if isinstance(channels_raw, str):
        channels = [c.strip() for c in channels_raw.split("\n") if c.strip()]
    elif isinstance(channels_raw, list):
        channels = [str(c).strip() for c in channels_raw if str(c).strip()]
    else:
        channels = []

    if not channels:
        return jsonify({"error": "Debe especificar al menos un canal de YouTube."}), 400

    task_id = str(uuid.uuid4())
    log_queue = queue.Queue()

    TASKS[task_id] = {
        "status": "running",
        "logs": [],
        "results": [],
        "videos": [],
        "progress": 0,
        "total_channels": len(channels),
        "processed_channels": 0,
        "error": None
    }
    TASK_QUEUES[task_id] = log_queue

    # Background worker thread
    def worker():
        all_results = []
        all_videos = []
        try:
            total_ch = len(channels)
            for idx, channel in enumerate(channels, start=1):
                def callback(msg):
                    log_msg = f"[{channel}] {msg}"
                    TASKS[task_id]["logs"].append(log_msg)
                    log_queue.put({"type": "log", "message": log_msg})

                callback(f"Iniciando canal {idx}/{total_ch}: {channel}")
                extracted_data = fetch_channel_videos_and_items(
                    channel_input=channel,
                    max_videos=max_videos,
                    progress_callback=callback,
                    use_whisper=use_whisper
                )
                # pyrefly: ignore [bad-index]
                all_results.extend(extracted_data["items"])
                # pyrefly: ignore [bad-index]
                all_videos.extend(extracted_data["videos"])

                TASKS[task_id]["processed_channels"] = idx
                progress_pct = int((idx / total_ch) * 100)
                TASKS[task_id]["progress"] = progress_pct
                log_queue.put({"type": "progress", "progress": progress_pct})

            TASKS[task_id]["results"] = all_results
            TASKS[task_id]["videos"] = all_videos
            TASKS[task_id]["progress"] = 100
            
            # Guardar automáticamente los archivos de resultados a disco en exports/
            try:
                auto_csv_filename = f"prompts_yt_{task_id[:8]}.csv"
                auto_csv_path = os.path.join(EXPORT_DIR, auto_csv_filename)
                export_to_csv(all_results, auto_csv_path)

                auto_xlsx_filename = f"prompts_yt_{task_id[:8]}.xlsx"
                auto_xlsx_path = os.path.join(EXPORT_DIR, auto_xlsx_filename)
                export_to_xlsx(all_results, auto_xlsx_path, videos=all_videos)

                auto_videos_filename = f"videos_yt_{task_id[:8]}.csv"
                auto_videos_path = os.path.join(EXPORT_DIR, auto_videos_filename)
                export_videos_to_csv(all_videos, auto_videos_path)

                save_msg = f"Archivos guardados en servidor de forma automática (exports/prompts_yt_{task_id[:8]}.* / videos_yt_{task_id[:8]}.csv)"
                TASKS[task_id]["logs"].append(save_msg)
                log_queue.put({"type": "log", "message": save_msg})
            except Exception as se:
                err_save_msg = f"Error al auto-guardar archivos en servidor: {str(se)}"
                TASKS[task_id]["logs"].append(err_save_msg)
                log_queue.put({"type": "log", "message": err_save_msg})

            completion_msg = f"¡Análisis finalizado con éxito! {len(all_results)} recursos/prompts extraídos y metadatos de {len(all_videos)} vídeos listos."
            TASKS[task_id]["logs"].append(completion_msg)
            log_queue.put({"type": "log", "message": completion_msg})
            log_queue.put({"type": "completed", "total": len(all_results)})
            # Marcar como completado DESPUÉS de encolar los mensajes finales,
            # para que el stream SSE los entregue antes de emitir "done".
            TASKS[task_id]["status"] = "completed"

        except Exception as e:
            TASKS[task_id]["error"] = str(e)
            err_msg = f"Error general en el análisis: {str(e)}"
            TASKS[task_id]["logs"].append(err_msg)
            log_queue.put({"type": "error", "message": err_msg})
            # Igual que en éxito: estado terminal al final para no cortar el stream
            TASKS[task_id]["status"] = "failed"

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()

    return jsonify({"task_id": task_id, "message": "Análisis iniciado."})

@app.route("/api/stream/<task_id>")
def stream_progress(task_id):
    """Server-Sent Events (SSE) stream for real-time progress update."""
    if task_id not in TASKS:
        return jsonify({"error": "Tarea no encontrada."}), 404

    q = TASK_QUEUES.get(task_id)

    def event_generator():
        # First send existing logs
        existing_logs = TASKS[task_id]["logs"]
        for log_line in existing_logs:
            yield f"data: {json.dumps({'type': 'log', 'message': log_line})}\n\n"

        while True:
            # pyrefly: ignore [missing-attribute]
            if TASKS[task_id]["status"] in ["completed", "failed"] and q.empty():
                yield f"data: {json.dumps({'type': 'done', 'status': TASKS[task_id]['status']})}\n\n"
                break
            try:
                # pyrefly: ignore [missing-attribute]
                msg = q.get(timeout=1.0)
                yield f"data: {json.dumps(msg)}\n\n"
            except queue.Empty:
                yield f"data: {json.dumps({'type': 'ping'})}\n\n"

    return Response(event_generator(), mimetype="text/event-stream")

@app.route("/api/results/<task_id>")
def get_results(task_id):
    if task_id not in TASKS:
        return jsonify({"error": "Tarea no encontrada."}), 404
    return jsonify(TASKS[task_id])

@app.route("/api/export/csv/<task_id>")
def export_csv_route(task_id):
    if task_id not in TASKS or TASKS[task_id]["status"] != "completed":
        return jsonify({"error": "Tarea no completada o no encontrada."}), 404

    filename = f"prompts_yt_{task_id[:8]}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)
    export_to_csv(TASKS[task_id]["results"], filepath)

    return send_file(
        filepath,
        mimetype="text/csv",
        as_attachment=True,
        download_name="prompts_youtube_extraidos.csv"
    )

@app.route("/api/export/xlsx/<task_id>")
def export_xlsx_route(task_id):
    if task_id not in TASKS or TASKS[task_id]["status"] != "completed":
        return jsonify({"error": "Tarea no completada o no encontrada."}), 404

    filename = f"prompts_yt_{task_id[:8]}.xlsx"
    filepath = os.path.join(EXPORT_DIR, filename)
    export_to_xlsx(TASKS[task_id]["results"], filepath, videos=TASKS[task_id]["videos"])

    return send_file(
        filepath,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="prompts_youtube_extraidos.xlsx"
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
