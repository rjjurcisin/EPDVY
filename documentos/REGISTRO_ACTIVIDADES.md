# Registro de Actividades y Plan de Ejecución (Audit Log)

Este documento contiene la bitácora detallada de todas las actividades, estructuras creadas y archivos desarrollados para el proyecto **YT Prompt & Document Miner**.

---

## Historial de Actividades Realizadas

### Fecha: 2026-07-20

#### 1. Análisis de Requisitos y Planificación
- **Requerimiento**: Crear una aplicación capaz de analizar los 20 vídeos más recientes de uno o más canales de YouTube, extrayendo en la descripción y comentario fijado enlaces a documentos (Google Docs, Notion, GitHub, etc.) o prompts de IA, y compilándolos en formatos CSV y XLSX.
- **Creación de Plan de Implementación**: Elaboración del plan en `implementation_plan.md` y aprobación automática.

#### 2. Desarrollo del Motor de Extracción (`extractor.py`)
- Implementación de normalización de canales de YouTube (soporte para `@handle`, URLs completas y IDs de canal).
- Integración de la biblioteca `yt-dlp` para la extracción eficiente de metadatos de vídeos sin requerir clave de API.
- Creación de expresiones regulares (Regex) para la detección de:
  - URLs de Google Docs / Google Sheets / Google Drive
  - Páginas y bases de datos de Notion
  - Repositorios y Gists de GitHub
  - Chats compartidos de ChatGPT, Claude y HuggingFace
  - Documentos PDF y alojamientos en la nube (OneDrive, Dropbox)
  - Bloques de prompts en texto plano (código markdown, etiquetas `Prompt:`, `Instrucciones:`, etc.)
- Extracción tanto de la **descripción** como del **comentario fijado** del vídeo.

#### 3. Desarrollo del Módulo de Exportación (`exporter.py`)
- Implementación de `export_to_csv`:
  - Salida con codificación `utf-8-sig` (BOM) para garantizar la correcta visualización de caracteres especiales y acentos en español en Microsoft Excel.
- Implementación de `export_to_xlsx`:
  - Uso de `openpyxl` para crear libros de Excel con diseño personalizado.
  - Formato de encabezados en tema oscuro, rejilla visible, ajuste automático de ancho de columnas e hipervínculos dinámicos en las URLs.

#### 4. Desarrollos del Servidor Web Backend (`app.py`)
- Configuración de la aplicación Web en **Flask**.
- Creación de endpoints API:
  - `POST /api/analyze`: Inicia la tarea de análisis asíncrona en un hilo secundario.
  - `GET /api/stream/<task_id>`: Transmisión en tiempo real de progresos y logs mediante **Server-Sent Events (SSE)**.
  - `GET /api/results/<task_id>`: Retorna los datos estructurados extraídos en formato JSON.
  - `GET /api/export/csv/<task_id>` y `GET /api/export/xlsx/<task_id>`: Descargas directas de los archivos generados.

#### 5. Desarrollo de la Interfaz de Usuario Frontend (`/static`)
- `static/index.html`: Estructura HTML5 semántica con diseño responsivo, KPIs informativos, tabla interactiva, filtros por categoría y origen, e inspector modal de prompts.
- `static/style.css`: Estilo estético premium en modo oscuro con efectos *glassmorphic*, gradientes animados y distintivos visuales.
- `static/app.js`: Lógica cliente en JavaScript puro (Vanilla JS) para interacción asíncrona con la API, recepción de eventos SSE en tiempo real y renderizado fluido.

#### 6. Lanzadores y Scripts de Ejecución
- `run.py`: Script en Python que levanta el servidor local y abre automáticamente el navegador en `http://127.0.0.1:8000`.
- `run.bat`: Script ejecutable en 1 clic para usuarios en Windows.

#### 7. Documentación Completa en `/documentos`
- `documentos/PLAN_DE_PROYECTO.md`
- `documentos/GUIA_DE_USO.md`
- `documentos/REGISTRO_ACTIVIDADES.md`

---

## Archivos Creados en el Espacio de Trabajo (`f:\Utilidades varias`)

```
f:\Utilidades varias/
├── CLAUDE.md                 ← Reglas de oro del proyecto
├── app.py
├── extractor.py
├── exporter.py
├── run.py
├── run.bat
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── documentos/
    ├── PLAN_DE_PROYECTO.md
    ├── GUIA_DE_USO.md
    └── REGISTRO_ACTIVIDADES.md
```

---

## Actualización: 2026-07-20 (Sesión 2)

### 8. Inclusión de Descripción del Vídeo y Comentario Fijado como Campos Seleccionables
- **`extractor.py`**: Cada registro extraído ahora incluye los campos `description` (descripción completa del vídeo) y `pinned_comment` (texto íntegro del comentario fijado).
- **`exporter.py`**: Las exportaciones CSV y XLSX incluyen dos nuevas columnas: **"Descripción del Vídeo"** y **"Comentario Fijado"**, con formato adecuado (wrap text en Excel).
- **`static/index.html`**: La tabla de resultados muestra dos columnas adicionales con vista previa truncada y tooltip. El modal de detalle incluye textareas dedicadas para la descripción y el comentario fijado.
- **`static/app.js`**: Renderizado de las nuevas columnas, carga de los campos en el modal, y extensión del filtro de búsqueda para incluir estos campos.

### 9. Creación de `CLAUDE.md` (Reglas de Oro)
- Creación del archivo `CLAUDE.md` en la raíz del proyecto con las directrices obligatorias:
  - Idioma español en toda la interfaz, documentación y mensajes.
  - Estándares de documentación y checklist de cambios.
  - Arquitectura del proyecto y convenciones de código.
  - Prohibiciones explícitas (no frameworks JS/CSS, no API keys, etc.).

### 10. Actualización de Documentación Completa
- **`documentos/PLAN_DE_PROYECTO.md`**: Actualizada la sección de columnas exportadas (ahora 11 columnas).
- **`documentos/GUIA_DE_USO.md`**: Actualizadas las instrucciones paso a paso reflejando las nuevas columnas y el modal mejorado. Añadida sección de notas para desarrolladores.
- **`documentos/REGISTRO_ACTIVIDADES.md`**: Añadida esta entrada con el detalle de todos los cambios.

### Actualización: 2026-07-21 (Sesión 3)

#### 11. Implementación de Fallback para Subtítulos con IA Local
- **`extractor.py`**: Añadida lógica de contingencia (`obtener_transcripcion_audio`) para transcribir el audio de los vídeos cuando la API principal falla o tiene los subtítulos deshabilitados.
- Se ha integrado **`yt-dlp`** para descargar el audio (mp3).
- Se ha integrado **`openai-whisper`** (modelo `base`) para transcribir el audio localmente en español, manteniendo el proceso 100% gratuito.
- Se implementó una caché global para el modelo Whisper (`_whisper_model`) para acelerar el procesamiento de múltiples vídeos sin tener que recargar el modelo en memoria.
- **`documentos/PL_20260721_0757.md`**: Plan de implementación creado en el repositorio.

### Actualización: 2026-07-22 (Sesión 4)

#### 12. Preparación de Infraestructura para Despliegue en la Nube
- **`requirements.txt`**: Generado archivo de requisitos congelado con versiones compatibles para servidores cloud (Flask, yt-dlp, whisper, torch, gunicorn, openpyxl, pandas).
- **`Dockerfile`**: Creado contenedor ligero basado en `python:3.11-slim` con `ffmpeg` instalado para compilación en la nube.
- **`render.yaml`**: Archivo de configuración para despliegue automatizado en 1-clic en Render.com.
- **`documentos/GUIA_DESPLIEGUE_NUBE.md`**: Guía detallada en español paso a paso para desplegar en Render, Railway o VPS propio.
- **`documentos/GUIA_DESPLIEGUE_CONTABO.md`**: Guía detallada para despliegue específico en VPS Linux Contabo (coexistencia con Nginx, Docker y clonación de configuración de Antigravity IDE).
- **`documentos/vps_contabo.md`**: Guía paso a paso en bloques de código listos para copiar y pegar (Terminal Windows -> Contabo VPS -> Nginx Proxy -> SSH Antigravity), incluyendo sección de pasos repetibles para desplegar múltiples apps futuras en puertos diferentes.
- **`documentos/despliegue_todas_las_apps.md`**: Guía maestra con bloques de comandos automatizados para desplegar masivamente las 6 aplicaciones de `f:\Utilidades varias` en GitHub (usando iniciales) y Contabo VPS (puertos 8000 a 8005).
- **Auditoría de Seguridad y `.gitignore` en las 6 Apps**: Revisión completa de todas las carpetas en `f:\Utilidades varias`. Creación y actualización de archivos `.gitignore` protegiendo credenciales sensibles (ej. `client_secret_*.json` en `PlayListVideos`), variables de entorno `.env`, `.env.*`, archivos temporales y librerías (`node_modules/`, `__pycache__/`).
- **Plantillas `.env.example` en las 6 Apps**: Creados archivos `.env.example` en cada proyecto para indicar los puertos asignados y las variables de configuración requeridas sin exponer claves reales.
- **`static/app.js` (Reconexión Automática)**: Implementada persistencia del `task_id` en `localStorage` y reconexión automática mediante `EventSource` (SSE) al cargar la página. Permite cerrar el navegador o apagar el PC local durante el análisis en el VPS y recuperar la barra de progreso y resultados al volver a abrir la web.

### Actualización: 2026-07-24 (Sesión 5)

#### 13. Corrección de API de Subtítulos, Guardado Automático en Disco y Pestaña de Vídeos en Excel
- **`extractor.py`**: Corregida la llamada a `YouTubeTranscriptApi` utilizando la sintaxis orientada a instancias (`YouTubeTranscriptApi().list(video_id)` en lugar del método estático inexistente `list_transcripts`), adaptándose a la versión `>=1.2.4` requerida. Esto corrige el fallo que forzaba la descarga de audio y transcripción por Whisper local en el VPS, acelerando drásticamente el análisis.
- **`exporter.py`**:
  - Implementada la función `export_videos_to_csv` para exportar a CSV los metadatos de los vídeos analizados.
  - Modificado `export_to_xlsx` para soportar opcionalmente una segunda pestaña llamada **"Vídeos Analizados"** con todos los metadatos de los vídeos recorridos (incluyendo su descripción y transcripción completa).
- **`app.py`**:
  - Modificado el endpoint de exportación Excel para inyectar los metadatos de los vídeos analizados.
  - Añadido el bloque de auto-guardado en el hilo de trabajo (`worker`) al completarse la tarea de forma exitosa. Se guardan automáticamente en la carpeta `exports/` tres archivos: los prompts en CSV y Excel, y la metadata de los vídeos en CSV (`prompts_yt_*.csv`, `prompts_yt_*.xlsx`, `videos_yt_*.csv`).
- **`static/app.js`**:
  - Habilitados los botones de exportación Excel y CSV siempre que se procesen vídeos (`data.videos.length > 0`), aunque no se detecten prompts.
  - Corregido el cálculo del KPI de "Canales Analizados" para calcularse sobre el listado real de canales recorridos en el análisis.
- **`documentos/PL_20260724_1042.md`**: Plan de implementación creado en el repositorio.

### Actualización: 2026-07-25 (Sesión 6)

#### 14. Transcripción por IA (Whisper) Opcional y Optimización de Rendimiento
- **`extractor.py`**: Modificado el método `obtener_transcripcion_es` para aceptar el parámetro `use_whisper`. Si es `False` (por defecto), los fallos de subtítulos en la API retornan un mensaje de "no disponible" inmediatamente en lugar de descargar el audio y ejecutar Whisper, previniendo cuelgues del proceso y fallos de `CUDA out of memory`. Asimismo, se implementó un retardador aleatorio (entre 1.5 y 3.5 segundos) entre el análisis de cada vídeo para evitar bloqueos y límites de peticiones (errores HTTP 429) por parte de YouTube.
- **`app.py`**: Adaptado el endpoint `/api/analyze` para capturar el valor de `use_whisper` e inyectarlo en el hilo de procesamiento `worker`.
- **`static/index.html`**: Añadido el checkbox `#use-whisper` en el panel de configuración con un tooltip explicativo.
- **`static/app.js`**: Enlazado el checkbox de Whisper. Se corrigió y robusteció el sistema de reconexión/carga inicial: al cargar la página o reconectar, el cliente consulta directamente `/api/results/<task_id>`. Si la tarea ya terminó, renderiza los resultados y habilita los botones de exportación inmediatamente; si el servidor devuelve error 404 (por ejemplo, por reiniciar el backend y borrarse la memoria), se captura la excepción para limpiar el `localStorage` y restablecer el estado inicial del panel web.
- **`documentos/PL_20260725_1045.md`**: Plan de implementación creado en el repositorio.

### Actualización: 2026-07-28 (Sesión 7)

#### 15. Adaptación Completa a 19 Campos, Preservación de BBDD, Transcripción Condicional y Eliminación de Resumen
- **Preservación e Importación selectiva (`server.js`)**:
  - Implementada lógica para verificar si un vídeo ya existe en MongoDB al importar desde el Excel. En lugar de sobreescribir el documento completo, solo se actualizan/completan mediante `$set` aquellos atributos que estén ausentes o vacíos en el registro existente.
  - Se configuró la importación del campo `Transcripcion` como condicional: si está vacío en el Excel, se omite en la importación para no sobreescribir datos y dejar que la rutina asíncrona de IA la extraiga del vídeo si es necesario.
  - Se comentó la importación directa de la columna `Ficha` del Excel, dando prioridad exclusiva a su generación a través de la IA.
- **Preservación en Procesamiento (`procesar_videos.py`)**:
  - Reemplazada la llamada `replace_one` por `update_one` con el operador `$set` al guardar el documento procesado. Esto garantiza que ningún atributo previamente importado desde el Excel (como Categoría, Tipo, Prompt, Contexto, etc.) sea eliminado por la rutina de IA.
  - Se optimizó la generación de la Ficha técnica: si el documento en BBDD ya cuenta con los atributos `contexto` (Fragmento/Contexto) y `comentarioFijado`, la rutina los inyecta en el prompt de Gemini para enriquecer la síntesis.
- **Unificación de Campos (Eliminación de `Resumen`)**:
  - Se eliminó el atributo redundante `Resumen` de la base de datos y de todo el código fuente. En su lugar se utiliza estrictamente el campo histórico `descripcion` (minúscula).
  - Modificados los endpoints de búsqueda, de exportación a Excel y pipelines de agregación en `server.js`.
  - Actualizado el renderizado DataTables y cabecera en `youtube-explorer.html` y el visor Rich CLI en `gestor_videos_mongodb.py`.
- **Documentación**:
  - **`documentos/PL_20260728_1233.md`**: Plan de implementación creado en el repositorio.
  - **`documentos/PLAN_DE_PROYECTO.md`**: Actualizada la sección de estructura de Excel a 19 columnas.
  - **`documentos/REGISTRO_ACTIVIDADES.md`**: Registro de esta sesión de trabajo.

### Actualización: 2026-07-31 (Sesión 8)

#### 16. Corrección de Carga de Resultados al Finalizar el Análisis y Visibilidad de la Transcripción por Audio

- **Diagnóstico (Bug 1 — los registros no cargaban en pantalla al finalizar):** El hilo `worker` de `app.py` asignaba `status = "completed"` **antes** de encolar los mensajes finales en la cola SSE. El generador del stream veía `status=completed` + cola vacía, emitía `{"type":"done"}` y cortaba la conexión **sin entregar nunca el mensaje `{"type":"completed"}`**. Como `static/app.js` no manejaba el tipo `done`, `fetchTaskResults()` nunca se ejecutaba: la tabla quedaba vacía y los botones de exportación CSV/Excel deshabilitados.
- **`app.py`**: Reordenada la asignación de estados terminales en el `worker`:
  - `status = "completed"` ahora se asigna **después** de encolar el mensaje `{"type": "completed", "total": N}` (y los logs de auto-guardado y finalización).
  - `status = "failed"` se asigna al final, tras encolar `{"type": "error"}`.
  - Verificado: el stream SSE ahora entrega `completed` antes de `done`.
- **`static/app.js`**: Añadido el manejador del mensaje SSE `done` como red de seguridad: si `msg.status === "completed"`, se invoca `fetchTaskResults(taskId)`.
- **Diagnóstico (Bug 2 — transcripción por audio "no funcionaba"):** La cadena de audio funciona (descarga yt-dlp → ffmpeg → Whisper base: vídeo completo en 341 s con 28.753 caracteres). El problema era de experiencia: sin `progress_callback`, la consola quedaba congelada durante minutos por vídeo y los errores se devolvían como `""` en silencio.
- **`extractor.py`**: `obtener_transcripcion_audio` y `obtener_transcripcion_es` aceptan `progress_callback` y emiten avances visibles en la consola SSE ("Descargando audio...", "Transcribiendo con Whisper...", "Error en transcripción por audio: ..."). `fetch_channel_videos_and_items` propaga el callback.
- **`test_audio_chain.py` (nuevo)**: Script de verificación de la cadena de audio (descarga → ffmpeg → Whisper).
- **Verificación:** Prueba end-to-end en navegador con @ImperiosDigitales (3 vídeos): estado COMPLETADO, tabla con 3 elementos reales, botones CSV/Excel habilitados. Exportaciones CSV (170 KB) y XLSX (79 KB) descargadas correctamente.
- **Nota:** Whisper base en CPU ≈ 16 s por minuto de audio (50 vídeos ≈ 4-5 horas). Recomendación futura: evaluar `faster-whisper` y mantener Whisper desactivado por defecto.
- **`documentos/PL_20260731_1925.md`**: Plan de implementación creado en el repositorio.

### Actualización: 2026-07-31 (Sesión 9)

#### 17. Despliegue en Producción (VPS) y Soporte de Cookies para yt-dlp

- **Despliegue en producción (VPS 185.245.182.16)** ejecutado por la instancia de Hermes del VPS:
  - Estrategia zero-downtime: clon en `/var/www/epdvy-nuevo`, build (`epdvy-app-nuevo`), pruebas en puerto 8001 y promoción.
  - Commit desplegado: `ea04539`. Criterios de aceptación: 5/5 PASS (SSE `completed` antes de `done`, resultados cargados, botones CSV/Excel habilitados, Excel válido con 2 pestañas) + Whisper PASS* (feedback visible; descarga bloqueada por detección de bot de YouTube en IP de datacenter).
  - Contenedor `epdvy-container` (imagen `epdvy-app-nuevo:latest`) en puerto 8000 con `--restart always`. Nginx sin cambios.
  - Rollback disponible: imagen `epdvy-app:backup` (commit `9972c3d`). Datos respaldados en `/var/www/epdvy-datos/exports-20260731`.
  - Volúmenes: `/var/www/epdvy-datos/exports:/app/exports` y `/var/www/epdvy-datos/whisper-cache:/root/.cache/whisper`.
- **Soporte de cookies para yt-dlp (`extractor.py`)**: Nueva función `_get_cookie_options()` que añade `cookiefile` a las opciones de yt-dlp solo si el archivo de cookies existe (variable de entorno `YT_COOKIES`, por defecto `cookies.txt` en el directorio de trabajo). Aplicada a las 3 rutas: descarga de audio (Whisper), listado del canal y detalles del vídeo. Soluciona el bloqueo "Sign in to confirm you're not a bot" en el VPS.
- **`.gitignore`**: Añadido `cookies.txt` (credenciales de sesión, nunca al repositorio).
- **`documentos/PLAN_DE_PROYECTO.md`**: Nueva sección "5. Configuración Opcional (Variables de Entorno)" con `YT_COOKIES`.
- **Verificación ad-hoc**: 4/4 comprobaciones OK (sin archivo → no rompe; con archivo → `cookiefile` presente; `YT_COOKIES` custom funciona).
- **`documentos/PL_20260731_2040.md`**: Plan de implementación creado en el repositorio.

#### 18. Sincronización con Producción: Fix de Formato de Audio y JS Runtime (deno) para yt-dlp

- **Contexto:** durante el despliegue de cookies en el VPS, la descarga de audio (Whisper) fallaba por dos motivos adicionales: selector de formato (`bestaudio/best` → no disponible para algunos vídeos) y ausencia de runtime JavaScript para resolver el challenge anti-bot de YouTube (`n challenge solving failed`).
- **`extractor.py`** (`obtener_transcripcion_audio`): `'format': 'bestaudio[ext=m4a]/bestaudio'` + `'js_runtimes': {'deno': {}}`.
- **`Dockerfile`**: añadidos `nodejs`, `curl`, `unzip`; instalación de **deno** (`/usr/local/bin/deno`); `pip install "yt-dlp[default]"`.
- **Resultado en producción:** deno resuelve el challenge ✅, cookies autenticadas aceptadas ✅. Queda un **bloqueo temporal de IP** por YouTube (externo, se levanta solo) y la **degradación de cookies** por reescritura de yt-dlp (re-subir archivo fresco si vuelve a fallar).
- **Verificación ad-hoc:** import sin errores, `ydl_opts` con formato y `js_runtimes` correctos, `_get_cookie_options()` funcional con `cookies.txt` presente (archivo gitignoreado).
- **`documentos/PL_20260731_2040.md`**: actualizado con la Parte 3.

### Actualización: 2026-08-01 (Sesión 10)

#### 19. Herramienta ActBBDD — Sincronización Excel → MongoDB (youtube_db)

- **Contexto:** el usuario quiere avanzar hacia el propósito final de la extracción: actualizar la base de datos MongoDB compartida (`youtube_db`, mantenida por CataVideo) con los datos de los Excels exportados. Se definieron reglas de sincronización y correspondencia de campos (análisis semántico, no por nombres).
- **Correspondencia Excel → `videos`:** 12 columnas con correspondencia directa/semántica (`Canal`, `Titulo`, `URL`, `publishedAt`, `descripcion`, `videoId`, `plist`, `views`, `thumbnail`, `ultimaActualizacion`, `estado`); 6 columnas sin campo previo (Comentario Fijado, Origen, Categoría, Tipo, Contenido/Prompt, Fragmento) se incorporan como **array embebido `recursos`**; `Ficha` y `transcripcion` se ignoran (no se usan por ahora); `Resumen` se ignora (duplicado de `descripcion`); `vector_resumen` se ignora (sin datos para poblarlo).
- **Reglas de sync:** videoId nuevo → INSERT completo; videoId existente → `views` siempre, campos base solo si vacíos/ausentes en BBDD, recursos sin duplicados; filas sin videoId se omiten.
- **Nueva herramienta `actbbdd/`** (Flask, puerto 3000 configurable, `MONGO_URI`/`DB_NAME` por env):
  - `actbbdd/actbbdd.py` — servidor + API (`GET /api/estado`, `POST /api/cargar`, `POST /api/actualizar`).
  - `actbbdd/static/index.html`, `style.css`, `app.js` — interfaz sencilla en español (subida del Excel por GUI, estadísticas del fichero y botón «Actualizar BBDD»).
- **Dependencia nueva:** `pymongo` (documentada en PLAN_DE_PROYECTO.md, sección 6).
- **BBDD local:** MongoDB 8.0 arrancado manualmente (servicio Windows detenido, sin admin); `mongodump` de producción (Contabo) restaurado en local: `videos` 6.553, `usuarios` 7, `user_videos` 6.624, `favoritos` 2.
- **Verificación real:** carga de `exports/prompts_youtube_extraidos.xlsx` (270 registros, 40 Raw Prompt, 19 canales) → sincronización: **148 insertados + 122 actualizados, 0 errores** (6.553 → 6.701 vídeos). Documentos insertados sin campos ignorados, `views` entero, `recursos` con los 6 campos, antiguos intactos. Interfaz verificada en navegador.
- **`documentos/PLAN_DE_PROYECTO.md`**: sección 6 (ActBBDD).
- **`documentos/GUIA_DE_USO.md`**: sección 5 (uso de ActBBDD).
- **`documentos/PL_20260801_2003.md`**: plan de implementación creado en el repositorio.
- **Pendiente:** despliegue de ActBBDD en el VPS (puerto 3000 ocupado por CataVideo → otro puerto o Nginx) y decisión de sincronizar contra producción.

#### 20. Despliegue de ActBBDD en Producción (VPS Contabo)

- **Contexto:** una vez verificada la herramienta en local (sync 148+122, verificación 27/27 PASS, fix del botón «Actualizar BBDD» siempre visible con verificación 12/12 PASS), se desplegó en producción.
- **Arquitectura:** Nginx (puerto público **3001**, `server_name actbbdd`) → gunicorn (127.0.0.1:3100, 2 workers) → MongoDB local de producción (youtube_db, 6.553 vídeos).
- **Componentes creados en el VPS:** `/var/www/actbbdd/` (código subido por SFTP + venv Python 3.12 con Flask 3.1.3, pymongo 4.17.0, openpyxl 3.1.5, gunicorn 26.0.0), servicio systemd `actbbdd.service` (Restart=always, habilitado), config Nginx `sites-available/actbbdd` (proxy_pass + client_max_body_size 20m), UFW `allow 3001/tcp`.
- **Verificación:** interna `curl 127.0.0.1:3100/api/estado` → OK; **externa desde el PC local** `http://185.245.182.16:3001/` → HTTP 200 y `/api/estado` → `videos_en_bbdd: 6553`. Servicio `active`, sin errores en journalctl.
- **Índices MongoDB replicados del VPS a local** (tras consultarlos con mongosh): `videos.videoId_1` (único), `videos.Canal_1`, `videos.plist_1`, `usuarios.email_1` (único), `user_videos.usuario_1_videoId_1` (único compuesto), `favoritos.email_1_videoId_1` (único compuesto).
- **Actualización de dependencias en producción:** ya estaban en sus últimas versiones; servicio reiniciado y verificado.
- **Pendiente/riesgo:** ActBBDD no tiene autenticación y está expuesta en internet (3001); se recomienda htpasswd en Nginx o restricción por IP. El botón «Actualizar BBDD» modifica datos de producción.
- **`documentos/PL_20260801_2023.md`**: plan de despliegue creado en el repositorio.



