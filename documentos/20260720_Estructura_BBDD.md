# Estructura de la Base de Datos: youtube_db

La base de datos elegida para el proyecto es **MongoDB**. A continuación se detalla la estructura de sus respectivas colecciones y el esquema de los documentos almacenados en ellas, extraídos a partir del código de inicialización y procesamiento.

## Base de Datos
- **Nombre:** `youtube_db`

---

## Colecciones

### 1. `usuarios`
Almacena las cuentas de usuario, sus credenciales (hasheadas) y los límites de su suscripción o rol.

**Esquema:**
```json
{
  "_id": "ObjectId",
  "nombre": "String (Nombre del usuario)",
  "email": "String (Correo electrónico, ÚNICO)",
  "password": "String (Hash de contraseña bcrypt)",
  "rol": "String ('profesional', 'medio', etc.)",
  "limiteVideos": "Integer (Número máximo de vídeos permitidos, ej. 30 o 999999)",
  "videosCount": "Integer (Vídeos procesados/asignados actualmente)",
  "fechaRegistro": "Date",
  "activo": "Boolean"
}
```
**Índices:**
- `email` (Ascendente, Único)

---

### 2. `videos`
Colección principal que almacena toda la metadata de los vídeos de YouTube, sus transcripciones y resúmenes generados por IA (Gemini/Whisper).

**Esquema:**
```json
{
  "_id": "String (Coincide con videoId)",
  "videoId": "String (ID de YouTube, ÚNICO)",
  "plist": "String (ID de la Playlist, si pertenece a alguna)",
  "Canal": "String (Nombre normalizado del canal, ej. sin '@')",
  "URL": "String (URL completa del vídeo)",
  "Titulo": "String",
  "views": "Integer (Número de visualizaciones)",
  "thumbnail": "String (URL de la miniatura)",
  "publishedAt": "String / Date (Fecha de publicación original)",
  "Resumen": "String (Descripción original o resumen inicial)",
  "descripcion": "String (Descripción de YouTube)",
  "Ficha": "String (HTML generado con diseño para la UI con resumen ejecutivo y metadata)",
  "Transcripcion": "String (Transcripción completa extraída vía CC o Whisper)",
  "ultimaActualizacion": "Date",
  "estado": "String (ej. 'alta')",
  "vector_resumen": "Array de Floats (Vectores/Embeddings para búsquedas semánticas)"
}
```
**Índices:**
- `videoId` (Ascendente, Único)
- `Canal` (Ascendente)
- `plist` (Ascendente)

---

### 3. `user_videos`
Colección pivot/relacional que asigna y vincula los vídeos procesados a los usuarios específicos para gestionar su catálogo personal y controlar sus límites.

**Esquema:**
```json
{
  "_id": "ObjectId",
  "usuario": "String (Email del usuario)",
  "videoId": "String (ID de YouTube del vídeo asignado)",
  "fechaAsignacion": "Date"
}
```
**Índices:**
- `usuario` + `videoId` (Ascendente, Único compuesto para evitar asignaciones duplicadas)

---

### 4. `favoritos`
Almacena los vídeos que cada usuario marca como favoritos desde la interfaz.

**Esquema:**
```json
{
  "_id": "ObjectId",
  "email": "String (Email del usuario)",
  "videoId": "String (ID de YouTube)"
}
```
**Índices:**
- `email` + `videoId` (Ascendente, Único compuesto para evitar favoritos repetidos)
