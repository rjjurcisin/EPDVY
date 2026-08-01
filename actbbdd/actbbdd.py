# -*- coding: utf-8 -*-
"""
ActBBDD — Herramienta web para actualizar la base de datos MongoDB (youtube_db)
a partir de los archivos Excel exportados por el Extractor de Prompts y Documentos.

Flujo:
  1. El usuario sube el archivo Excel por la interfaz web.
  2. La app muestra estadísticas del fichero (registros, prompts por tipo, canales).
  3. Con el botón «Actualizar BBDD» sincroniza la colección `videos`:
     - videoId nuevo          -> INSERT completo.
     - videoId existente      -> UPDATE selectivo:
         * `views` se actualiza SIEMPRE (el Excel trae las últimas).
         * los campos base solo se actualizan si en la BBDD están vacíos/ausentes.
         * los recursos (prompts/enlaces) se incorporan en un array `recursos`
           sin duplicados.
     - Campos ignorados: Resumen, vector_resumen, Ficha, Transcripcion.

Configuración (variables de entorno):
  MONGO_URI  (default: mongodb://127.0.0.1:27017)
  DB_NAME    (default: youtube_db)
  PORT       (default: 3000)
"""

import os
import io
import re
from collections import Counter
from typing import Dict, List, Any, Tuple

from flask import Flask, request, jsonify, send_from_directory
from openpyxl import load_workbook
from pymongo import MongoClient

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(_BASE_DIR, "static")

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017")
DB_NAME = os.environ.get("DB_NAME", "youtube_db")
PORT = int(os.environ.get("PORT", "3000"))

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")

# Archivos Excel subidos en memoria: nombre -> bytes (por si se recarga)
UPLOADS: Dict[str, bytes] = {}

# ---------------------------------------------------------------------------
# Mapeo de columnas del Excel (hoja "Recursos y Prompts Encontrados")
# ---------------------------------------------------------------------------
# Columnas que se ignoran por decisión de negocio
COLUMNAS_IGNORADAS = {"ficha", "transcripcion"}

# Columnas base del vídeo (campo MongoDB -> columna Excel)
CAMPOS_BASE = [
    ("videoId", "videoId"),
    ("plist", "plist"),
    ("Canal", "Canal"),
    ("URL", "URL del Vídeo"),
    ("Titulo", "Título del Vídeo"),
    ("views", "views"),
    ("thumbnail", "thumbnail"),
    ("publishedAt", "Fecha Publicación"),
    ("descripcion", "Descripción del Vídeo"),
    ("ultimaActualizacion", "ultimaActualizacion"),
    ("estado", "estado"),
]

# Campos que forman parte del array `recursos`
CAMPOS_RECURSO = [
    ("comentario_fijado", "Comentario Fijado"),
    ("origen", "Origen"),
    ("categoria", "Categoría"),
    ("tipo", "Tipo"),
    ("contenido", "Contenido Encontrado / Prompt"),
    ("fragmento", "Fragmento / Contexto"),
]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def _normalizar(nombre: str) -> str:
    """Normaliza el nombre de una columna para buscar coincidencias robustas."""
    return re.sub(r"\s+", " ", str(nombre or "")).strip().lower()


def _parse_int(valor: Any) -> Any:
    """Convierte a entero cuando es posible; si no, devuelve el valor original."""
    if valor is None:
        return None
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        try:
            return int(valor)
        except (ValueError, TypeError):
            return valor
    texto = str(valor).strip().replace(",", "").replace(".", "")
    if texto.isdigit():
        return int(texto)
    return valor


def _valor_no_vacio(valor: Any) -> bool:
    """Indica si un valor del Excel es útil (no None y no cadena vacía)."""
    if valor is None:
        return False
    if isinstance(valor, str):
        return bool(valor.strip())
    return True


def _campo_vacio_en_bbdd(doc: dict, campo: str) -> bool:
    """Indica si el campo de un documento de la BBDD está vacío o ausente."""
    valor = doc.get(campo)
    if valor is None:
        return True
    if isinstance(valor, str):
        return not valor.strip()
    return False


def _normalizar_fecha(valor: Any) -> Any:
    """Convierte fechas datetime a string ISO para coherencia en MongoDB."""
    if hasattr(valor, "isoformat") and not isinstance(valor, str):
        try:
            return valor.isoformat()
        except Exception:
            return valor
    return valor


# ---------------------------------------------------------------------------
# Lectura y análisis del Excel
# ---------------------------------------------------------------------------
def _leer_filas(datos_bytes: bytes) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Lee la hoja principal del Excel y devuelve (filas como dicts, errores)."""
    errores = []
    try:
        wb = load_workbook(io.BytesIO(datos_bytes), read_only=True, data_only=True)
    except Exception as e:
        return [], [f"No se pudo abrir el archivo Excel: {e}"]

    # Hoja principal: "Recursos y Prompts Encontrados" o la primera disponible
    if "Recursos y Prompts Encontrados" in wb.sheetnames:
        ws = wb["Recursos y Prompts Encontrados"]
    else:
        ws = wb[wb.sheetnames[0]]

    filas_dict = []
    headers = []
    for fila in ws.iter_rows(values_only=True):
        if not headers:
            headers = [_normalizar(c) for c in fila]
            if not any(headers):
                errores.append("La primera fila no contiene encabezados de columna.")
                wb.close()
                return [], errores
            continue
        # Ignorar filas completamente vacías
        if all(c is None or (isinstance(c, str) and not c.strip()) for c in fila):
            continue
        fila_dict = {}
        for idx, valor in enumerate(fila):
            if idx < len(headers):
                fila_dict[headers[idx]] = valor
        filas_dict.append(fila_dict)
    wb.close()
    return filas_dict, errores


def _calcular_stats(filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calcula las estadísticas del Excel cargado."""
    total = len(filas)
    tipos = Counter()
    categorias = Counter()
    canales = set()

    for fila in filas:
        tipo = str(fila.get("tipo", "") or "").strip()
        categoria = str(fila.get("categoría", "") or "").strip()
        canal = str(fila.get("canal", "") or "").strip()
        if tipo:
            tipos[tipo] += 1
        if categoria:
            categorias[categoria] += 1
        if canal:
            canales.add(canal)

    # Desglose de prompts (Raw Prompt) por categoría
    prompts_por_categoria = Counter()
    for fila in filas:
        if str(fila.get("tipo", "") or "").strip().lower() == "raw prompt":
            cat = str(fila.get("categoría", "") or "").strip() or "Sin categoría"
            prompts_por_categoria[cat] += 1

    return {
        "total_registros": total,
        "tipos": dict(tipos.most_common()),
        "categorias": dict(categorias.most_common()),
        "prompts_por_categoria": dict(prompts_por_categoria.most_common()),
        "canales_diferentes": len(canales),
        "canales": sorted(canales),
    }


# ---------------------------------------------------------------------------
# Sincronización con MongoDB
# ---------------------------------------------------------------------------
def _construir_documento(fila: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any], str]:
    """Construye (doc_base, recurso, videoId) a partir de una fila del Excel.

    Devuelve los campos base del vídeo, el recurso extraído y el videoId.
    """
    doc_base = {}
    recurso = {}
    for campo_mongo, columna_excel in CAMPOS_BASE:
        clave = _normalizar(columna_excel)
        valor = fila.get(clave)
        if campo_mongo == "views":
            valor = _parse_int(valor)
        elif campo_mongo in ("publishedAt", "ultimaActualizacion"):
            valor = _normalizar_fecha(valor)
        if _valor_no_vacio(valor):
            doc_base[campo_mongo] = valor

    for campo_mongo, columna_excel in CAMPOS_RECURSO:
        clave = _normalizar(columna_excel)
        valor = fila.get(clave)
        if _valor_no_vacio(valor):
            recurso[campo_mongo] = valor

    video_id = str(doc_base.get("videoId", "") or "").strip()
    return doc_base, recurso, video_id


def _clave_recurso(recurso: Dict[str, Any]) -> str:
    """Clave de deduplicación de un recurso dentro del array `recursos`."""
    return "|".join(
        str(recurso.get(k, "") or "").strip() for k in ("categoria", "tipo", "contenido")
    )


def sincronizar_excel(datos_bytes: bytes) -> Dict[str, Any]:
    """Sincroniza el Excel con la colección `videos` siguiendo las reglas definidas."""
    filas, errores_lectura = _leer_filas(datos_bytes)
    if errores_lectura:
        return {"ok": False, "errores": errores_lectura}

    stats = _calcular_stats(filas)

    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    coleccion = client[DB_NAME]["videos"]

    insertados = 0
    actualizados = 0
    sin_cambios = 0
    sin_video_id = 0
    errores_sync = []
    videos_en_bbdd_antes = coleccion.count_documents({})

    for fila in filas:
        doc_base, recurso, video_id = _construir_documento(fila)
        if not video_id:
            sin_video_id += 1
            continue

        try:
            existente = coleccion.find_one({"videoId": video_id})

            if existente is None:
                # --- Caso 1: videoId nuevo -> INSERT ---
                nuevo_doc = dict(doc_base)
                if recurso:
                    nuevo_doc["recursos"] = [recurso]
                coleccion.insert_one(nuevo_doc)
                insertados += 1
                continue

            # --- Caso 2: videoId existente -> UPDATE selectivo ---
            updates: Dict[str, Any] = {}

            # views: siempre (el Excel representa las últimas)
            if "views" in doc_base:
                updates["views"] = doc_base["views"]

            # Campos base: solo si en la BBDD están vacíos/ausentes
            for campo in ("Canal", "Titulo", "URL", "publishedAt", "descripcion",
                          "plist", "thumbnail", "ultimaActualizacion", "estado"):
                if campo in doc_base and _campo_vacio_en_bbdd(existente, campo):
                    updates[campo] = doc_base[campo]

            # Recursos: incorporar sin duplicados
            if recurso:
                recursos_actuales = existente.get("recursos") or []
                claves_existentes = {_clave_recurso(r) for r in recursos_actuales}
                if _clave_recurso(recurso) not in claves_existentes:
                    recursos_actuales.append(recurso)
                    updates["recursos"] = recursos_actuales

            if updates:
                coleccion.update_one({"_id": existente["_id"]}, {"$set": updates})
                actualizados += 1
            else:
                sin_cambios += 1
        except Exception as e:
            errores_sync.append(f"{video_id}: {e}")

    client.close()

    return {
        "ok": True,
        "stats": stats,
        "resultado": {
            "videos_en_bbdd_antes": videos_en_bbdd_antes,
            "insertados": insertados,
            "actualizados": actualizados,
            "sin_cambios": sin_cambios,
            "filas_sin_video_id": sin_video_id,
            "errores": errores_sync[:20],
            "videos_en_bbdd_despues": videos_en_bbdd_antes + insertados,
        },
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/api/cargar", methods=["POST"])
def cargar_excel():
    """Recibe el archivo Excel, lo analiza y devuelve sus estadísticas."""
    archivo = request.files.get("archivo")
    if archivo is None:
        return jsonify({"error": "No se recibió ningún archivo."}), 400

    nombre = archivo.filename or "sin_nombre.xlsx"
    datos = archivo.read()
    UPLOADS[nombre] = datos

    filas, errores = _leer_filas(datos)
    if errores:
        return jsonify({"error": "; ".join(errores)}), 400

    stats = _calcular_stats(filas)
    return jsonify({"ok": True, "archivo": nombre, "stats": stats})


@app.route("/api/actualizar", methods=["POST"])
def actualizar_bbdd():
    """Ejecuta la sincronización del Excel cargado contra MongoDB."""
    body = request.json or {}
    nombre = body.get("archivo", "")
    datos = UPLOADS.get(nombre)

    if datos is None:
        return jsonify({"error": "El archivo no está cargado. Súbelo de nuevo."}), 400

    try:
        resultado = sincronizar_excel(datos)
    except Exception as e:
        return jsonify({"error": f"Error al sincronizar: {e}"}), 500

    if not resultado.get("ok"):
        return jsonify({"error": "; ".join(resultado.get("errores", []))}), 400

    return jsonify(resultado)


@app.route("/api/estado", methods=["GET"])
def estado_bbdd():
    """Devuelve el estado actual de la colección `videos` en MongoDB."""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        videos = client[DB_NAME]["videos"].count_documents({})
        client.close()
        return jsonify({"ok": True, "videos_en_bbdd": videos, "mongo_uri": MONGO_URI, "db_name": DB_NAME})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    print(f"ActBBDD arrancando en http://127.0.0.1:{PORT}  (Mongo: {MONGO_URI} / {DB_NAME})")
    app.run(host="0.0.0.0", port=PORT, debug=False)
