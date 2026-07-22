# Guía Paso a Paso para Despliegue en VPS Contabo y Configuración de Antigravity IDE

Documento técnico listo para copiar y pegar comandos en tu terminal local y en tu VPS Linux de Contabo.

---

## 💻 1. COMANDOS EN TU PC (WINDOWS LOCAL)

Abre la consola (CMD o PowerShell) en la carpeta de tu proyecto (`f:\Utilidades varias\Extractor de Prompts y Documentos en Vídeos de YouTube`):

```bash
# Paso 1.1: Inicializar repositorio Git local
git init

# Paso 1.2: Añadir todos los archivos
git add .
git commit -m "Preparado para VPS Contabo con Docker y Whisper"

# Paso 1.3: Conectar con tu repositorio en GitHub y subir el código
# (Sustituye la URL por la de tu repositorio privado o público en GitHub)
git branch -M main
git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git
git push -u origin main

# Paso 1.4: Copiar tu configuración de Antigravity IDE de Windows a tu VPS
# (Sustituye TU_IP_CONTABO por la dirección IP de tu servidor)
scp -r C:\Users\USER\.gemini\config root@TU_IP_CONTABO:~/.gemini/
```

---

## 🐧 2. COMANDOS EN TU VPS (LINUX CONTABO)

Conéctate mediante SSH desde tu consola:
```bash
ssh root@TU_IP_CONTABO
```

### Paso 2.1: Instalar Docker y Docker Compose (si no los tienes)
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo systemctl enable --now docker
```

### Paso 2.2: Descargar el proyecto y ejecutar con Docker
```bash
# Crear directorio de trabajo
mkdir -p /var/www
cd /var/www

# Clonar tu repositorio desde GitHub
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git yt-extractor
cd yt-extractor

# Construir la imagen Docker (instala Python 3.11, Whisper e instaladores con FFmpeg)
docker build -t yt-extractor .

# Lanzar el contenedor aislado en segundo plano en el puerto 8000
docker run -d \
  --name yt-extractor \
  --restart=always \
  -p 8000:8000 \
  -v /var/www/yt-extractor/exports:/app/exports \
  yt-extractor
```

---

## 🌐 3. CONFIGURACIÓN DE NGINX Y CERTIFICADO SSL (HTTPS)

Sin tocar tu web actual, crearemos un proxy inverso para un subdominio (ejemplo: `extractor.tudominio.com`).

### Paso 3.1: Crear la configuración en Nginx
```bash
cat << 'EOF' > /etc/nginx/sites-available/extractor.tudominio.com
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
        
        # Conexión persistente Server-Sent Events (SSE) para la barra de progreso
        proxy_set_header Connection '';
        proxy_buffering off;
        proxy_read_timeout 3600s;
    }
}
EOF
```
*(Recuerda cambiar `extractor.tudominio.com` por tu propio dominio o subdominio)*.

### Paso 3.2: Activar la web en Nginx y añadir SSL Gratis con Certbot
```bash
# Enlazar la configuración y recargar Nginx
ln -s /etc/nginx/sites-available/extractor.tudominio.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# Obtener certificado de seguridad HTTPS gratuito con Certbot
certbot --nginx -d extractor.tudominio.com
```

---

## 🤖 4. CONFIGURAR ANTIGRAVITY IDE EN EL VPS (USO REMOTO)

1. En tu VS Code local, instala la extensión **Remote - SSH**.
2. Presiona `F1` o `Ctrl+Shift+P`, selecciona `Remote-SSH: Connect to Host...` e introduce: `root@TU_IP_CONTABO`.
3. Una vez conectado al servidor, ve a **File -> Open Folder** y abre `/var/www/yt-extractor`.
4. **Antigravity IDE** utilizará los archivos importados en `~/.gemini/` y funcionará con todas las reglas, skills y plugins exactamente igual que en tu ordenador local.

---

## 🔄 5. PASOS REPETIBLES PARA OTRAS APLICACIONES FUTURAS

Cuando crees **otra nueva aplicación** con Antigravity IDE y quieras subirla a tu mismo VPS Contabo, el proceso es muy rápido porque Docker, Nginx y la configuración de Antigravity (`~/.gemini/`) ya están listos. Solo debes hacer lo siguiente:

### 1. En tu PC: Subir la nueva app a GitHub
```bash
cd /ruta/a/tu/nueva-app
git init
git add .
git commit -m "Initial commit de nueva app"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/NUEVA-APP.git
git push -u origin main
```

### 2. En tu VPS Contabo: Clonar y lanzar en un NUEVO PUERTO
*(Docker permite correr infinitas apps independientes. La única regla es cambiar el puerto externo, por ejemplo: 8001, 8002, 8003...)*

```bash
cd /var/www
git clone https://github.com/TU_USUARIO/NUEVA-APP.git nueva-app
cd nueva-app

# Construir imagen con nombre único
docker build -t nueva-app-image .

# Ejecutar mapeando a un nuevo puerto libre (ejemplo: 8001 en lugar de 8000)
docker run -d \
  --name contenedor-nueva-app \
  --restart=always \
  -p 8001:8000 \
  nueva-app-image
```

### 3. En Nginx: Crear un nuevo subdominio apuntando al nuevo puerto (8001)
```bash
cat << 'EOF' > /etc/nginx/sites-available/nueva-app.tudominio.com
server {
    server_name nueva-app.tudominio.com;
    client_max_body_size 500M;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# Activar y añadir SSL Gratis con Certbot
ln -s /etc/nginx/sites-available/nueva-app.tudominio.com /etc/nginx/sites-enabled/
systemctl reload nginx
certbot --nginx -d nueva-app.tudominio.com
```

### 💡 Resumen del patrón para cualquier app futura:
1. **GitHub:** Subir repositorio.
2. **Docker:** `docker build` y `docker run -p PUERTO_NUEVO:8000`.
3. **Nginx:** Crear subdominio apuntando a `http://127.0.0.1:PUERTO_NUEVO` y `certbot`.

---

## ⚡ 6. CÓMO ACTUALIZAR EL CÓDIGO (SUBIR CAMBIOS Y APLICAR EN EL VPS)

Cada vez que modifiques código en tu PC (como la reconexión automática que acabamos de hacer), sigue estos pasos:

### 1. En la Terminal de tu PC (Windows):
```bash
cd "f:\Utilidades varias\Extractor de Prompts y Documentos en Vídeos de YouTube"

# Registrar los cambios
git add .
git commit -m "Actualización de código"
git push origin main
```

### 2. En la Terminal de tu VPS (Contabo):
```bash
cd /var/www/epdvy

# Bajar los cambios desde GitHub
git pull origin main

# Reconstruir la imagen de Docker y reiniciar el contenedor
docker build -t epdvy-app .
docker restart epdvy-container
```


