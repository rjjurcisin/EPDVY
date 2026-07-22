# Plan de Implementación: Extracción de Metadata Completa de Vídeos

El objetivo es actualizar la aplicación actual para que, además de los prompts y enlaces que ya extrae, recopile toda la información de los vídeos según la estructura definida para la colección `videos` en MongoDB (omitiendo `transcripcion` y `vector_resumen`).

## User Review Required

> [!IMPORTANT]
> **Cambio de Estructura de Datos:**
> Actualmente, la aplicación devuelve una lista plana de recursos (prompts/enlaces). Al añadir la metadata completa de los vídeos, propongo que la función principal de extracción devuelva un diccionario con dos listas:
> 1. `items`: La lista actual de prompts y enlaces encontrados (para no romper la exportación CSV/Excel existente).
> 2. `videos`: Una nueva lista con los objetos de metadata de cada vídeo analizado, listos para ser insertados en MongoDB en el futuro.
> 
> ¿Estás de acuerdo con este enfoque dual o prefieres que todo se combine en un único objeto por vídeo?

## Open Questions

> [!WARNING]
> **Campo `Ficha` (HTML generado):** 
> El documento menciona que el campo `Ficha` es "HTML generado con diseño para la UI con resumen ejecutivo y metadata". Para esta fase de recolección de datos, ¿debemos generar un HTML básico por defecto o preferirías que dejemos este campo como un string vacío (o `null`) para que otra parte del sistema lo genere posteriormente junto con los resúmenes de IA?
>
> **Campo `Resumen`:**
> Se describe como "Descripción original o resumen inicial". ¿Lo rellenamos con un extracto (ej. primeros 250 caracteres) de la descripción de YouTube por ahora?

## Proposed Changes

---

### Módulo Extractor (`extractor.py`)

Se modificará el núcleo de extracción para capturar los nuevos datos proporcionados por `yt-dlp`.

#### [MODIFY] `extractor.py`
- Importar `datetime` para manejar las fechas de actualización.
- En la función `fetch_channel_videos_and_items`, inicializar una lista `all_videos = []` adicional a `all_extracted_items`.
- Dentro del bucle de procesamiento de vídeos, extraer de `video_details` los siguientes campos extra:
  - `videoId`: Se obtiene de `video.get("id")`.
  - `plist`: Se obtiene de `playlist_id` si se está iterando una playlist.
  - `Canal`: Ya lo tenemos (`channel_title`).
  - `URL`: Ya lo tenemos (`video_url`).
  - `Titulo`: Ya lo tenemos (`video_title`).
  - `views`: Extraer `video_details.get("view_count", 0)`.
  - `thumbnail`: Extraer `video_details.get("thumbnail", "")`.
  - `publishedAt`: Extraer la fecha (ya se hace, pero asegurando un formato compatible).
  - `descripcion`: Ya la tenemos.
  - Generar el campo `ultimaActualizacion` usando `datetime.datetime.utcnow()`.
  - Generar los campos por defecto para `estado` ("alta"), `Ficha` y `Resumen`.
- Añadir el objeto de metadata del vídeo a `all_videos`.
- Cambiar el valor de retorno de la función para devolver: `{"items": all_extracted_items, "videos": all_videos}`.

---

### Aplicación Principal y Exportación (`app.py` y `exporter.py`)

Al cambiar el tipo de retorno del extractor, la aplicación debe adaptarse para seguir funcionando correctamente y, opcionalmente, exportar también los datos de los vídeos.

#### [MODIFY] `app.py`
- En el worker (background thread) dentro de `start_analysis`, capturar el nuevo formato de diccionario.
- Guardar los `items` en `TASKS[task_id]["results"]` y los `videos` en `TASKS[task_id]["videos"]`.
- (Opcional) Proveer una nueva ruta de API `/api/results_videos/<task_id>` si el frontend necesita acceder a los vídeos estructurados.
- En las rutas de exportación (`/api/export/csv/...` y `/api/export/xlsx/...`), pasar específicamente `TASKS[task_id]["results"]` a las funciones de exportación para mantener la funcionalidad intacta.

#### [MODIFY] `exporter.py`
- Inicialmente, los exportadores pueden permanecer igual, ya que seguirán recibiendo la lista plana de `items`.
- Como mejora futura, se podría añadir una segunda hoja de cálculo en el archivo `.xlsx` (en `export_to_xlsx`) titulada "Vídeos Analizados" para mostrar un listado general de los metadatos recolectados.

## Verification Plan

### Manual Verification
1. Ejecutar el análisis para un canal de prueba desde la interfaz web.
2. Comprobar que el proceso finaliza correctamente y que la descarga de CSV y Excel sigue funcionando y mostrando los enlaces y prompts.
3. Verificar a través de una petición a la API (`/api/results/<task_id>`) que en el JSON resultante existe un nodo `videos` con todos los campos especificados: `videoId`, `plist`, `Canal`, `URL`, `Titulo`, `views`, `thumbnail`, `publishedAt`, `Resumen`, `descripcion`, `Ficha`, `ultimaActualizacion`, y `estado`.
4. Revisar que los campos `transcripcion` y `vector_resumen` **no** estén presentes en dichos objetos.
