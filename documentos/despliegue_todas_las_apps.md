# Guía Completa de Despliegue Masivo para carpetas en `f:\Utilidades varias`

Este documento contiene los comandos exactos listos para copiar y pegar para desplegar todas las aplicaciones de tu carpeta `f:\Utilidades varias` en tu servidor VPS Contabo usando GitHub, Docker y Nginx.

---

## 📊 TABLA DE PROYECTOS Y REPOSITORIOS (INICIALES)

| Carpeta Original | Repositorio GitHub (Iniciales) | Puerto Docker | Subdominio Sugerido |
|---|---|---|---|
| `Extractor de Prompts y Documentos en Vídeos de YouTube` | **`EPDVY`** | `8000` | `epdvy.catavideo.com` |
| `PlayListVideos` | **`PLV`** | `8001` | `plv.catavideo.com` |
| `experimentos con linux` | **`ECL`** | `8002` | `ecl.catavideo.com` |
| `flow-image-generator` | **`FIG`** | `8003` | `fig.catavideo.com` |
| `transcripcion-videos-youtube` | **`TVY`** | `8004` | `tvy.catavideo.com` |
| `vibes-content-generator` | **`VCG`** | `8005` | `vcg.catavideo.com` |

---

## 💻 PARTE 1: COMANDOS EN TU PC (WINDOWS LOCAL)

Abre tu consola de Windows (CMD o PowerShell) y ejecuta ordenadamente estos bloques:

```bash
# -------------------------------------------------------------
# 1. Extractor de Prompts y Documentos en Vídeos de YouTube (EPDVY)
# -------------------------------------------------------------
cd "f:\Utilidades varias\Extractor de Prompts y Documentos en Vídeos de YouTube"
git init
git add .
git commit -m "Despliegue EPDVY"
git branch -M main
git remote add origin https://github.com/rjjurcisin/EPDVY.git
git push -u origin main

# -------------------------------------------------------------
# 2. PlayListVideos (PLV)
# -------------------------------------------------------------
cd "f:\Utilidades varias\PlayListVideos"
git init
git add .
git commit -m "Despliegue PLV"
git branch -M main
git remote add origin https://github.com/rjjurcisin/PLV.git
git push -u origin main

# -------------------------------------------------------------
# 3. experimentos con linux (ECL)
# -------------------------------------------------------------
cd "f:\Utilidades varias\experimentos con linux"
git init
git add .
git commit -m "Despliegue ECL"
git branch -M main
git remote add origin https://github.com/rjjurcisin/ECL.git
git push -u origin main

# -------------------------------------------------------------
# 4. flow-image-generator (FIG)
# -------------------------------------------------------------
cd "f:\Utilidades varias\flow-image-generator"
git init
git add .
git commit -m "Despliegue FIG"
git branch -M main
git remote add origin https://github.com/rjjurcisin/FIG.git
git push -u origin main

# -------------------------------------------------------------
# 5. transcripcion-videos-youtube (TVY)
# -------------------------------------------------------------
cd "f:\Utilidades varias\transcripcion-videos-youtube"
git init
git add .
git commit -m "Despliegue TVY"
git branch -M main
git remote add origin https://github.com/rjjurcisin/TVY.git
git push -u origin main

# -------------------------------------------------------------
# 6. vibes-content-generator (VCG)
# -------------------------------------------------------------
cd "f:\Utilidades varias\vibes-content-generator"
git init
git add .
git commit -m "Despliegue VCG"
git branch -M main
git remote add origin https://github.com/rjjurcisin/VCG.git
git push -u origin main
```

*(Copiar configuración global de Antigravity IDE una sola vez al VPS)*:
```bash
scp -r C:\Users\USER\.gemini\config root@TU_IP_CONTABO:~/.gemini/
```

---

## 🐧 PARTE 2: COMANDOS EN EL VPS (LINUX CONTABO)

Conéctate por SSH: `ssh root@TU_IP_CONTABO` y crea los contenedores Docker:

```bash
# -------------------------------------------------------------
# Preparación del directorio base
# -------------------------------------------------------------
mkdir -p /var/www
cd /var/www

# -------------------------------------------------------------
# 1. EPDVY (Puerto 8000)
# -------------------------------------------------------------
git clone https://github.com/TU_USUARIO/EPDVY.git epdvy
cd /var/www/epdvy
docker build -t epdvy-app .
docker run -d --name epdvy-container --restart=always -p 8000:8000 -v /var/www/epdvy/exports:/app/exports epdvy-app

# -------------------------------------------------------------
# 2. PLV (Puerto 8001)
# -------------------------------------------------------------
cd /var/www
git clone https://github.com/rjjurcisin/PLV.git plv
cd /var/www/plv
docker build -t plv-app .
docker run -d --name plv-container --restart=always -p 8001:8000 plv-app

# -------------------------------------------------------------
# 3. ECL (Puerto 8002)
# -------------------------------------------------------------
cd /var/www
git clone https://github.com/rjjurcisin/ECL.git ecl
cd /var/www/ecl
docker build -t ecl-app .
docker run -d --name ecl-container --restart=always -p 8002:8000 ecl-app

# -------------------------------------------------------------
# 4. FIG (Puerto 8003)
# -------------------------------------------------------------
cd /var/www
git clone https://github.com/rjjurcisin/FIG.git fig
cd /var/www/fig
docker build -t fig-app .
docker run -d --name fig-container --restart=always -p 8003:8000 fig-app

# -------------------------------------------------------------
# 5. TVY (Puerto 8004)
# -------------------------------------------------------------
cd /var/www
git clone https://github.com/rjjurcisin/TVY.git tvy
cd /var/www/tvy
docker build -t tvy-app .
docker run -d --name tvy-container --restart=always -p 8004:8000 tvy-app

# -------------------------------------------------------------
# 6. VCG (Puerto 8005)
# -------------------------------------------------------------
cd /var/www
git clone https://github.com/rjjurcisin/VCG.git vcg
cd /var/www/vcg
docker build -t vcg-app .
docker run -d --name vcg-container --restart=always -p 8005:8000 vcg-app
```

---

## 🌐 PARTE 3: CONFIGURACIÓN NGINX Y CERTIFICADOS SSL EN EL VPS

Ejecuta este bloque único en tu VPS para crear todos los subdominios en Nginx y darles HTTPS automático con Certbot:

```bash
# 1. EPDVY (epdvy.catavideo.com -> 8000)
cat << 'EOF' > /etc/nginx/sites-available/epdvy.catavideo.com
server {
    server_name epdvy.catavideo.com;
    client_max_body_size 500M;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header Connection '';
        proxy_buffering off;
        proxy_read_timeout 3600s;
    }
}
EOF

# 2. PLV (plv.catavideo.com -> 8001)
cat << 'EOF' > /etc/nginx/sites-available/plv.catavideo.com
server {
    server_name plv.catavideo.com;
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

# 3. ECL (ecl.catavideo.com -> 8002)
cat << 'EOF' > /etc/nginx/sites-available/ecl.catavideo.com
server {
    server_name ecl.catavideo.com;
    client_max_body_size 500M;
    location / {
        proxy_pass http://127.0.0.1:8002;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# 4. FIG (fig.catavideo.com -> 8003)
cat << 'EOF' > /etc/nginx/sites-available/fig.catavideo.com
server {
    server_name fig.catavideo.com;
    client_max_body_size 500M;
    location / {
        proxy_pass http://127.0.0.1:8003;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# 5. TVY (tvy.catavideo.com -> 8004)
cat << 'EOF' > /etc/nginx/sites-available/tvy.catavideo.com
server {
    server_name tvy.catavideo.com;
    client_max_body_size 500M;
    location / {
        proxy_pass http://127.0.0.1:8004;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# 6. VCG (vcg.catavideo.com -> 8005)
cat << 'EOF' > /etc/nginx/sites-available/vcg.catavideo.com
server {
    server_name vcg.catavideo.com;
    client_max_body_size 500M;
    location / {
        proxy_pass http://127.0.0.1:8005;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
EOF

# Enlazar todos los sitios a Nginx y recargar
ln -s /etc/nginx/sites-available/*.catavideo.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# Activar SSL HTTPS para todos los subdominios de una vez
certbot --nginx -d epdvy.catavideo.com -d plv.catavideo.com -d ecl.catavideo.com -d fig.catavideo.com -d tvy.catavideo.com -d vcg.catavideo.com
```
