# Guía de Uso: YT Prompt & Document Miner

Bienvenido a la Guía de Uso oficial de **YT Prompt & Document Miner**. Esta aplicación te permite analizar los vídeos más recientes de canales de YouTube para extraer automáticamente prompts de Inteligencia Artificial y enlaces a documentos o utilidades en descripciones y comentarios fijados.

---

## 1. Requisitos e Instalación

La aplicación está lista para usarse en este entorno. Cuenta con todas las dependencias requeridas instaladas:
- **Python 3.14+**
- Librerías: `Flask`, `yt-dlp`, `openpyxl`, `pandas`, `requests`

---

## 2. Iniciar la Aplicación

Existen dos formas sencillas de arrancar el sistema:

### Opción A (Recomendada - 1 Clic):
Haz doble clic en el archivo **`run.bat`** situado en la raíz del proyecto.
Esto iniciará el servidor web y abrirá automáticamente tu navegador en `http://127.0.0.1:8000`.

### Opción B (Desde Línea de Comandos):
Ejecuta el siguiente comando en la terminal:
```bash
python run.py
```

---

## 3. Instrucciones Paso a Paso

1. **Ingresar Canales**:
   - En el panel izquierdo, escribe una o varias URLs de canales de YouTube o sus handles (por ejemplo `@DotCSV`, `@midulive`, `@mouredev`).
   - Puedes colocar un canal por línea.

2. **Seleccionar Límite de Vídeos**:
   - Usa el deslizador para elegir cuántos vídeos recientes deseas analizar por canal (el valor por defecto es **20**).

3. **Iniciar el Análisis**:
   - Presiona el botón **"Iniciar Análisis"**.
   - Verás en tiempo real la barra de progreso y la consola de registros (logs) mostrando el avance vídeo por vídeo.

4. **Explorar y Filtrar Resultados**:
   - Al finalizar, la tabla de resultados se poblará automáticamente.
   - La tabla incluye columnas de **Descripción del Vídeo** y **Comentario Fijado** con una vista previa truncada del texto; pasa el ratón sobre la celda para ver más detalle, o pulsa **"Detalle"** para inspeccionar el contenido completo.
   - Puedes buscar por cualquier palabra clave en el cuadro de búsqueda (la búsqueda también filtra por el texto de la descripción y el comentario fijado).
   - Utiliza los selectores de **Categoría** (Google Docs, Notion, GitHub, Prompts, etc.) o **Origen** (Descripción / Comentario Fijado) para filtrar la información.
   - Haz clic en **"Detalle"** en cualquier fila para inspeccionar en una ventana modal: el prompt completo, la descripción íntegra del vídeo y el comentario fijado. Puedes copiarlo con un clic.

5. **Exportar a CSV o XLSX (Excel)**:
   - Haz clic en **"CSV"** para descargar un archivo `.csv` compatible con Excel (codificado en UTF-8 con BOM para acentos en español).
   - Haz clic en **"Excel (.xlsx)"** para descargar un libro de Excel formateado con estilos visuales e hipervínculos activos en las URLs.
   - Ambos formatos incluyen las columnas de **Descripción del Vídeo** y **Comentario Fijado** con el texto completo.

---

## 4. Notas para Desarrolladores

Las reglas de desarrollo, convenciones de idioma y directrices del proyecto se encuentran documentadas en el archivo **`CLAUDE.md`** ubicado en la raíz del proyecto. Cualquier agente de IA o colaborador debe leerlo antes de realizar modificaciones.

---

## 5. Herramienta ActBBDD (Actualización de la Base de Datos MongoDB)

**ActBBDD** es una herramienta web auxiliar que actualiza la base de datos MongoDB `youtube_db` (colección `videos`) a partir de los archivos Excel exportados por el extractor.

### Requisitos
- MongoDB accesible en `MONGO_URI` (por defecto `mongodb://127.0.0.1:27017`).
- Librería `pymongo` (instalada en `venv_win`).

### Iniciar ActBBDD
```bash
unset PYTHONPATH && ./venv_win/Scripts/python.exe actbbdd/actbbdd.py
```
Se abrirá en `http://127.0.0.1:3000`. (Variables de entorno: `MONGO_URI`, `DB_NAME`, `PORT`.)

### Uso paso a paso
1. **Cargar el fichero**: pulsa «Seleccionar archivo», elige el `.xlsx` exportado por el extractor (p. ej. `prompts_youtube_extraidos.xlsx`) y pulsa **«📂 Cargar y analizar»**.
2. **Revisar estadísticas**: verás el número total de registros, los prompts por tipo (Raw Prompt / URL), los prompts por categoría y los canales diferentes del fichero.
3. **Actualizar la BBDD**: pulsa **«🚀 Actualizar BBDD»**. La herramienta inserta los `videoId` nuevos y actualiza los existentes (siempre `views`; el resto de campos solo si están vacíos en la BBDD; los recursos se añaden al array `recursos` sin duplicados).
4. **Resultado**: se muestra el resumen de la sincronización (insertados, actualizados, sin cambios y errores).
