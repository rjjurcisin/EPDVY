@echo off
:: Script para subir los cambios locales a GitHub y recordar comandos para el VPS de Contabo

echo [1/3] Agregando archivos modificados a git...
git add .

echo [2/3] Creando commit...
git commit -m "Solucion Whisper y Auto-guardado en Servidor"

echo [3/3] Subiendo cambios a GitHub (rama main)...
git push origin main

echo.
echo ==============================================================
echo  ¡CAMBIOS SUBIDOS CORRECTAMENTE A GITHUB!
echo ==============================================================
echo.
echo Para actualizar la aplicacion en tu VPS de Contabo, conectate
echo por SSH y ejecuta los siguientes comandos ordenadamente:
echo.
echo   cd /var/www/epdvy
echo   git pull
echo   docker build -t epdvy-app .
echo   docker stop epdvy-container
echo   docker rm epdvy-container
echo   docker run -d --name epdvy-container --restart=always -p 8000:8000 -v /var/www/epdvy/exports:/app/exports epdvy-app
echo.
echo ==============================================================
pause
