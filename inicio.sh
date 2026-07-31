#!/bin/bash

# Script para iniciar/verificar los servicios web y el contenedor Docker en Ubuntu

echo "========================================================="
echo "=== Iniciando servicios de la aplicación YouTube Miner ==="
echo "========================================================="

# 1. Asegurar que Docker está activo y configurado para iniciar en el arranque
if ! systemctl is-active --quiet docker; then
    echo "[+] El servicio Docker está apagado. Iniciando..."
    sudo systemctl start docker
fi
sudo systemctl enable docker --quiet

# 2. Asegurar que Nginx está activo y configurado para iniciar en el arranque
if ! systemctl is-active --quiet nginx; then
    echo "[+] El servicio Nginx está apagado. Iniciando..."
    sudo systemctl start nginx
fi
sudo systemctl enable nginx --quiet

# 3. Determinar y entrar al directorio del proyecto
PROJECT_DIR=""
if [ -d "/var/www/epdvp" ]; then
    PROJECT_DIR="/var/www/epdvp"
elif [ -d "/var/www/epdvy" ]; then
    PROJECT_DIR="/var/www/epdvy"
else
    echo "[-] Error: No se encontró la carpeta del proyecto en /var/www/epdvp ni /var/www/epdvy"
    exit 1
fi

cd "$PROJECT_DIR"
echo "[+] Entrando al directorio del proyecto: $PROJECT_DIR"

# 4. Verificar estado del contenedor Docker
CONTAINER_NAME="epdvy-container"

if [ "$(docker ps -q -f name=$CONTAINER_NAME)" ]; then
    echo "[✓] El contenedor '$CONTAINER_NAME' ya está en ejecución."
elif [ "$(docker ps -aq -f status=exited -f name=$CONTAINER_NAME)" ]; then
    echo "[+] El contenedor existe pero estaba apagado. Iniciando..."
    docker start $CONTAINER_NAME
else
    echo "[+] El contenedor no existe. Compilando e iniciando desde cero..."
    docker build -t epdvy-app .
    docker run -d --name $CONTAINER_NAME -p 8000:8000 --restart always epdvy-app
fi

echo "========================================================="
echo "[✓] Proceso finalizado. Aplicación lista en puerto 80."
echo "========================================================="
docker ps -f name=$CONTAINER_NAME
