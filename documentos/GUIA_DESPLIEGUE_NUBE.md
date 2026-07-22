# Guía Paso a Paso: Despliegue de la Aplicación en la Nube

Esta guía te explica cómo subir tu aplicación **YT Prompt & Document Miner** a un servidor en la nube para que procese canales enteros y transcripciones por audio sin ocupar la CPU, memoria ni ancho de banda de tu PC local.

---

## Opción 1: Despliegue Gratuito / Económico en Render.com (Recomendada)

**Render** permite conectar directamente tu repositorio de GitHub y construir la aplicación automáticamente usando el `Dockerfile` que acabamos de crear (el cual incluye `ffmpeg` e instaladores de Python).

### Pasos:

1. **Subir tu proyecto a GitHub:**
   - Si aún no tienes el código en GitHub, crea un repositorio privado o público en [GitHub.com](https://github.com).
   - Sube la carpeta de tu proyecto a ese repositorio (asegúrate de incluir `Dockerfile`, `requirements.txt`, `app.py`, `extractor.py`, `exporter.py`, etc.).

2. **Crear cuenta en Render:**
   - Regístrate en [Render.com](https://render.com) iniciando sesión con tu cuenta de GitHub.

3. **Crear Nuevo Web Service:**
   - Haz clic en el botón **New +** y selecciona **Web Service**.
   - Conecta tu repositorio de GitHub recién creado.
   - En **Language / Environment**, selecciona **Docker** (Render detectará automáticamente tu `Dockerfile`).
   - En **Instance Type**:
     - Puedes empezar con el plan gratuito (Free), aunque debido al uso de PyTorch/Whisper para audios largos, un plan Starter (unos $7/mes con 1 GB RAM) evitará reinicios por falta de memoria RAM.
   - Haz clic en **Create Web Service**.

4. **¡Listo!**
   - Render construirá la imagen de Docker e iniciará tu servidor.
   - Te dará una dirección web (ejemplo: `https://yt-prompt-miner.onrender.com`).
   - Ahora puedes acceder desde tu móvil, tablet o cualquier ordenador, lanzar la extracción y **cerrar tu navegador o apagar tu PC local**. El servidor seguirá procesando en segundo plano.

---

## Opción 2: Despliegue en Railway.app

**Railway** es una alternativa muy rápida que ofrece $5 de crédito inicial sin tarjeta.

### Pasos:
1. Regístrate en [Railway.app](https://railway.app) con tu cuenta de GitHub.
2. Haz clic en **New Project** -> **Deploy from GitHub repo**.
3. Selecciona tu repositorio.
4. Railway detectará el `Dockerfile` y compilará la aplicación automáticamente.
5. En la pestaña **Settings** -> **Networking**, haz clic en **Generate Domain** para obtener tu enlace público HTTPS.

---

## Opción 3: Servidor VPS propio (Hetzner, DigitalOcean, Linode)

Si procesas cientos de vídeos diariamente con transcripción de audio por IA, la opción más potente es un servidor VPS (desde $4 a $6/mes):

### Comandos para ejecutar en tu VPS (Ubuntu / Debian):
```bash
# 1. Clonar tu repositorio
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo

# 2. Construir la imagen de Docker
docker build -t yt-miner .

# 3. Lanzar la app en segundo plano (puerto 8000)
docker run -d -p 8000:8000 --restart always --name extractor-yt yt-miner
```

Accedes desde tu navegador a `http://IP_DE_TU_SERVIDOR:8000` y estará corriendo 24/7.
