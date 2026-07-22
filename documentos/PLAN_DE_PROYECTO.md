# Plan de Proyecto: Extractor de Prompts y Documentos en YouTube (YT Prompt Miner)

## 1. Visión General
Esta aplicación ha sido diseñada para analizar de forma automatizada los vídeos más recientes (por defecto los 20 más recientes) de uno o varios canales de YouTube. Su objetivo principal es extraer en la **descripción del vídeo** o en el **comentario fijado**:
- Enlaces a documentos y utilidades (Google Docs, Google Sheets, Notion, GitHub, Google Drive, ChatGPT share links, PDFs, Pastebin, etc.).
- Prompts de Inteligencia Artificial insertados directamente en texto dentro de los comentarios o la descripción.
- Compilación y estructuración de los datos encontrados para su posterior exportación a un archivo **CSV** o **XLSX (Excel)**.

---

## 2. Arquitectura de la Aplicación

```
┌──────────────────────────────────────────────────────────────────┐
│                 Interfaz Web (Frontend Dashboard)                │
│  - index.html: Panel responsivo glassmorphism en tema oscuro     │
│  - style.css: Diseño de vanguardia con animaciones y badges      │
│  - app.js: Comunicación asíncrona, SSE streaming, filtros modal  │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ API REST + Server-Sent Events
┌─────────────────────────────────▼────────────────────────────────┐
│                 Servidor Flask / API (Backend)                   │
│  - app.py: Gestión de endpoints, colas y streaming de logs       │
└─────────────────────────────────┬────────────────────────────────┘
                                  │
         ┌────────────────────────┴────────────────────────┐
         ▼                                                 ▼
┌─────────────────────────┐                       ┌─────────────────┐
│ Motor Extractor         │                       │ Motor Exportador│
│ (extractor.py)          │                       │ (exporter.py)   │
│ - yt-dlp & Regex Engine │                       │ - CSV (utf-8)   │
│ - Patrones de Links     │                       │ - XLSX (Excel   │
│ - Patrones de Prompts   │                       │   estilizado)   │
└─────────────────────────┘                       └─────────────────┘
```

---

## 3. Especificación de Categorías Extraídas

### Documentos y Enlaces:
1. **Google Doc/Sheet**: Documentos y hojas de cálculo de Google (`docs.google.com`).
2. **Google Drive**: Archivos y carpetas compartidas (`drive.google.com`).
3. **Notion Page**: Páginas y bases de datos en Notion (`notion.so`, `notion.site`).
4. **GitHub Repo/Gist**: Repositorios de código y gists (`github.com`, `gist.github.com`).
5. **ChatGPT Share**: Enlaces compartidos de chats y prompts (`chatgpt.com/share`, `chat.openai.com/share`).
6. **Claude / Plataformas IA**: Entornos compartidos en HuggingFace o Claude.
7. **Pastebin / Snippets**: Enlaces a códigos y notas (`pastebin.com`, `hastebin.com`).
8. **Documentos PDF / Cloud**: Enlaces directos a archivos PDF, Dropbox u OneDrive.

### Prompts en Texto Plano:
- Bloques de código markdown (```...```).
- Encabezados explícitos (`Prompt:`, `System Prompt:`, `Instrucciones:`, `Copy this prompt:`, `Prompt de ChatGPT:`).
- Estructuras típicas de instrucciones de IA ("Actúa como...", "Quiero que actúes como...", "You are an expert...").

---

## 4. Estructura del Documento CSV / XLSX Generado

Cada fila del documento generado incluye las siguientes columnas:
1. **Canal**: Nombre del canal de YouTube.
2. **Título del Vídeo**: Título completo del vídeo analizado.
3. **URL del Vídeo**: Enlace directo al vídeo de YouTube.
4. **Fecha Publicación**: Fecha de publicación del vídeo.
5. **Descripción del Vídeo**: Texto completo de la descripción del vídeo de YouTube.
6. **Comentario Fijado**: Texto íntegro del comentario fijado (si existe).
7. **Origen**: Indica si el recurso se encontró en la `Descripción` o en el `Comentario Fijado`.
8. **Categoría**: Tipo de recurso (Google Doc, Notion, GitHub, Prompt en Texto, etc.).
9. **Tipo**: `URL` o `Raw Prompt`.
10. **Contenido Encontrado / Prompt**: La URL exacta extraída o el texto completo del Prompt.
11. **Fragmento / Contexto**: Muestra del texto circundante donde se detectó el elemento.
