# CLAUDE.md — Reglas de Oro del Proyecto

> Este archivo define las directrices obligatorias para cualquier agente de IA (Claude, Gemini, Copilot, etc.) que trabaje en este repositorio.
> **Lectura obligatoria antes de cualquier modificación.**

---

## 🌐 Idioma del Proyecto

- **Todo el proyecto está en español.** Cualquier texto visible al usuario (interfaz, mensajes de error, logs, alertas, documentación, nombres de columnas, tooltips) **debe estar escrito en español**.
- Los comentarios en el código fuente deben estar en **español**.
- Los nombres de variables, funciones y clases pueden estar en **inglés** (estándar de programación), pero los docstrings y descripciones internas deben ser en **español**.
- Los commits, changelogs y registros de actividades se redactan en **español**.

---

## 📚 Documentación Obligatoria

### Archivos de Documentación (carpeta `documentos/`)

| Archivo | Propósito |
|---|---|
| `PLAN_DE_PROYECTO.md` | Visión general, arquitectura, categorías soportadas y estructura de datos exportados. |
| `GUIA_DE_USO.md` | Instrucciones paso a paso para el usuario final. |
| `REGISTRO_ACTIVIDADES.md` | Bitácora cronológica de todas las actividades realizadas (audit log). |
| `PL_YYYYMMDD_HHMM.md` | Plan de implementación individual para cada intervención. |

### Reglas de Documentación

1. **Toda nueva funcionalidad debe documentarse** en los tres archivos anteriores antes de considerarse terminada.
2. **GUIA_DE_USO.md** debe reflejar fielmente el estado actual de la interfaz y las opciones disponibles.
3. **PLAN_DE_PROYECTO.md** debe actualizarse si se añaden nuevas columnas, categorías, endpoints o cambios de arquitectura.
4. **REGISTRO_ACTIVIDADES.md** debe contener una entrada datada para cada sesión de trabajo con un resumen claro de los cambios realizados.
5. **CLAUDE.md** (este archivo) no se modifica sin aprobación explícita del usuario.
6. **Planes de Implementación**: En lugar de sobreescribir un único archivo o usar los artefactos internos del IDE, se debe **crear físicamente** un archivo nuevo por cada intervención en la carpeta `documentos/` con el formato `PL_YYYYMMDD_HHMM.md` (ej. `PL_20260720_2102.md`).
7. **WALKTHROUGH y TAREAS (IDE vs Proyecto)**: Aunque el entorno (IDE) genere artefactos internos como `implementation_plan.md` o `walkthrough.md`, **DEBES** crear obligatoriamente estos documentos en el propio repositorio (`documentos/`) para que persistan.
---

## 🏗️ Arquitectura del Proyecto

```
f:\Utilidades varias\Extractor de Prompts y Documentos en Vídeos de YouTube/
├── CLAUDE.md                 ← Reglas de oro (este archivo)
├── app.py                    ← Servidor Flask + API REST + SSE
├── extractor.py              ← Motor de extracción (yt-dlp + Regex)
├── exporter.py               ← Exportación a CSV y XLSX
├── run.py                    ← Lanzador del servidor web
├── run.bat                   ← Lanzador en 1 clic (Windows)
├── static/
│   ├── index.html            ← Interfaz web (HTML5 semántico)
│   ├── style.css             ← Estilos premium modo oscuro
│   └── app.js                ← Lógica cliente (Vanilla JS)
├── exports/                  ← Archivos exportados (CSV/XLSX)
└── documentos/
    ├── PLAN_DE_PROYECTO.md   ← Plan técnico y arquitectura
    ├── GUIA_DE_USO.md        ← Guía del usuario final
    └── REGISTRO_ACTIVIDADES.md ← Bitácora de cambios
```

---

## 🔑 Reglas de Oro para Desarrollo

### 1. No romper la funcionalidad existente
- Antes de modificar un módulo, verificar que los imports funcionan correctamente.
- Tras cualquier cambio, reiniciar el servidor (`python run.py`) y comprobar que la aplicación carga sin errores.

### 2. Consistencia en la estructura de datos
- Cada registro extraído (item) debe contener **todos** los campos definidos:
  - `channel_name`, `video_title`, `video_url`, `upload_date`
  - `description`, `pinned_comment`
  - `source`, `category`, `type`, `content`, `snippet`
- Si se añade un campo nuevo al extractor, debe propagarse a:
  1. `extractor.py` → diccionario `record`
  2. `exporter.py` → columnas CSV y XLSX
  3. `static/index.html` → tabla y modal de detalle
  4. `static/app.js` → renderizado y filtros
  5. `documentos/PLAN_DE_PROYECTO.md` → sección de columnas

### 3. Interfaz de usuario
- La interfaz utiliza un **diseño oscuro premium** con efectos glassmorphism.
- Todos los textos, etiquetas, placeholders, tooltips y mensajes de alerta deben estar en **español**.
- Se utiliza la fuente **Plus Jakarta Sans** para texto general y **JetBrains Mono** para bloques de código.
- Los iconos provienen de **Font Awesome 6.4+**.
- No se utilizan frameworks CSS (no TailwindCSS, no Bootstrap). Solo **CSS vanilla**.
- No se utilizan frameworks JS (no React, no Vue). Solo **JavaScript vanilla**.

### 4. Backend
- El servidor es **Flask** con servidor de desarrollo integrado en el puerto **8000**.
- La comunicación en tiempo real usa **Server-Sent Events (SSE)** vía `/api/stream/<task_id>`.
- Las tareas de análisis se ejecutan en **hilos secundarios** (`threading.Thread`).
- La extracción de datos de YouTube se realiza con **yt-dlp** (sin API key).

### 5. Exportaciones
- **CSV**: Codificación `utf-8-sig` (con BOM) para compatibilidad con Excel en español.
- **XLSX**: Formato estilizado con `openpyxl` — encabezados oscuros, hipervínculos activos, anchos de columna auto-ajustados y filas alternas sombreadas.

---

## ⚠️ Prohibiciones Explícitas

- ❌ **No escribir interfaces, mensajes o documentación en inglés.**
- ❌ **No añadir dependencias sin documentar** en el plan de proyecto.
- ❌ **No eliminar columnas de datos** sin actualizar toda la cadena (extractor → exporter → frontend → documentación).
- ❌ **No usar librerías de frontend** (React, Vue, Angular, jQuery, Tailwind, Bootstrap).
- ❌ **No requerir API keys de YouTube** — el proyecto funciona exclusivamente con `yt-dlp`.
- ❌ **No modificar este archivo (CLAUDE.md)** sin aprobación explícita del usuario.
- ❌ **No confundir artefactos internos con documentación del proyecto**: Los planes y resúmenes DEBEN guardarse en `documentos/`, no dejarse únicamente como artefactos temporales del agente.

---

## ✅ Checklist Antes de Finalizar Cualquier Cambio

- [ ] ¿El código se ejecuta sin errores (`python run.py`)?
- [ ] ¿Los imports de todos los módulos funcionan correctamente?
- [ ] ¿Los nuevos campos se propagan por toda la cadena de datos?
- [ ] ¿La interfaz web carga y muestra los datos correctamente?
- [ ] ¿Las exportaciones CSV y XLSX incluyen las nuevas columnas?
- [ ] ¿La documentación en `documentos/` está actualizada?
- [ ] ¿Todo el texto visible al usuario está en español?
