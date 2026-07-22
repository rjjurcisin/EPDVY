# Guía Completa: Migración Local a VPS Contabo con Docker y Antigravity IDE

Esta guía detalla los pasos exactos para subir tu código desde tu PC local a tu VPS Linux en **Contabo**, donde ya tienes una web funcionando. Usaremos **Docker** para aislar la app en el puerto 8000 y **Nginx** como Proxy Inverso para no interferir con tu web actual, además de clonar tu configuración de **Antigravity IDE**.

---

## 💻 PARTE 1: En tu Ordenador Actual (Windows)

### Paso 1.1: Detener la app local
Cierra la consola negra (`run.bat`) o presiona `Ctrl + C` en tu terminal para liberar tu PC.

### Paso 1.2: Subir el proyecto a GitHub
Abre tu terminal en la carpeta del proyecto y ejecuta:
```bash
# 1. Inicializar repositorio (si no lo habías hecho)
git init

# 2. Guardar todos los archivos
git add .
git commit -m "Preparado para VPS con Docker y Whisper"

# 3. Conectar a tu repositorio de GitHub (sustituye tu URL)
git branch -M main
git remote add origin https://github.com/TU_USUARIO/TU_REPOSITO.git
git push -u origin main
```

### Paso 1.3: Copiar tu configuración de Antigravity IDE
Tu configuración global (skills, reglas y plugins) se encuentra en la ruta:
`C:\Users\USER\.gemini\config`

Copia la carpeta `.gemini` para enviarla al VPS en la siguiente parte.

---

## 🐧 PARTE 2: En tu VPS Linux de Contabo

Conéctate por SSH a tu servidor Contabo: `ssh root@TU_IP_CONTABO`

### Paso 2.1: Instalar Docker (si no lo tienes instalado)
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo systemctl enable --now docker
```

### Paso 2.2: Clonar el proyecto y desplegar con Docker
```bash
# 1. Crear carpeta y clonar código
cd /var/www
git clone https://github.com/TU_USUARIO/TU_REPOSITO.git yt-extractor
cd yt-extractor

# 2. Construir la imagen Docker (incluye Python 3.11, Whisper y FFmpeg)
docker build -t yt-extractor .

# 3. Encender el contenedor (mapeado al puerto interno 8000 y persistiendo las descargas en /exports)
docker run -d \
  --name yt-extractor \
  --restart=always \
  -p 8000:8000 \
  -v /var/www/yt-extractor/exports:/app/exports \
  yt-extractor
```

---

## 🌐 PARTE 3: Conectar a tu Web Existente sin Interferir (Nginx + SSL Gratis)

Dado que ya tienes una web corriendo en los puertos 80/443 de tu VPS, utilizaremos **Nginx** como Proxy Inverso usando un subdominio (ej: `extractor.tudominio.com`).

### Paso 3.1: Crear archivo de configuración en Nginx
```bash
nano /etc/nginx/sites-available/extractor.tudominio.com
```

Pega el siguiente contenido (cambia `extractor.tudominio.com` por tu subdominio):
```nginx
server {
    server_name extractor.tudominio.com;

    client_max_body_size 500M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        
        # SSE Support para la barra de progreso en vivo
        proxy_set_header Connection '';
        proxy_buffering off;
        proxy_read_timeout 3600s;
    }
}
```

### Paso 3.2: Activar el subdominio y Certificado SSL (HTTPS)
```bash
# Activar la web
ln -s /etc/nginx/sites-available/extractor.tudominio.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# Obtener certificado SSL gratis (Certbot)
certbot --nginx -d extractor.tudominio.com
```

---

## 🤖 PARTE 4: Configurar Antigravity IDE en tu VPS

Para usar **Antigravity IDE** en el VPS con la misma configuración que en tu PC:

1. **Ruta de Configuración en Linux:** En Linux, la carpeta equivalente es `~/.gemini/config` (en la carpeta home del usuario root o tu usuario en el VPS).
2. **Copiar Configuración:**
   Copia el contenido de `C:\Users\USER\.gemini\config` de tu PC a `~/.gemini/config` en tu VPS usando `scp`:
   ```bash
   # Ejecutar desde tu PC Windows:
   scp -r C:\Users\USER\.gemini\config root@TU_IP_CONTABO:~/.gemini/
   ```
3. **Conexión remota con VS Code:**
   Instala la extensión **Remote - SSH** en VS Code en tu ordenador local y conéctate a tu VPS Contabo (`ssh root@TU_IP_CONTABO`). Abrirás directamente la carpeta `/var/www/yt-extractor` y Antigravity IDE funcionará en remoto exactamente con las mismas reglas, skills y plugins.
