import os
import sys
import time
import webbrowser
import threading

# Asegurar que el directorio de trabajo sea el del propio script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app

def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000")

if __name__ == "__main__":
    print("==========================================================")
    print("  YT Prompt & Document Miner - Iniciando Aplicación Web   ")
    print("==========================================================")
    print("  Accede en tu navegador a: http://127.0.0.1:8000        ")
    print("==========================================================")
    
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=8000, debug=False)
