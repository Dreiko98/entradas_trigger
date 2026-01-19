#!/usr/bin/env python3
"""
Monitor de cambios en la web de entradas del Valencia CF
Detecta cambios en el código fuente y envía notificaciones via Telegram
"""

import hashlib
import time
import os
import requests
from datetime import datetime

# Configuración
URL_TO_MONITOR = "https://www.valenciacf.com/entradas"
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 60))  # segundos entre checks
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Headers para simular un navegador real
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}


def get_page_hash(url: str) -> tuple[str, str]:
    """Obtiene el contenido de la página y su hash"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        content = response.text
        content_hash = hashlib.md5(content.encode()).hexdigest()
        return content_hash, content
    except requests.RequestException as e:
        print(f"[{datetime.now()}] Error al obtener la página: {e}")
        return None, None


def send_telegram_notification(message: str) -> bool:
    """Envía notificación via Telegram"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"[{datetime.now()}] Telegram no configurado. Mensaje: {message}")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print(f"[{datetime.now()}] Notificación enviada via Telegram")
        return True
    except requests.RequestException as e:
        print(f"[{datetime.now()}] Error enviando notificación: {e}")
        return False


def main():
    print("=" * 60)
    print("🦇 MONITOR DE ENTRADAS VALENCIA CF 🦇")
    print("=" * 60)
    print(f"URL: {URL_TO_MONITOR}")
    print(f"Intervalo de chequeo: {CHECK_INTERVAL} segundos")
    print(f"Telegram configurado: {'Sí' if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID else 'No'}")
    print("=" * 60)
    
    # Obtener hash inicial
    print(f"[{datetime.now()}] Obteniendo estado inicial de la página...")
    previous_hash, _ = get_page_hash(URL_TO_MONITOR)
    
    if previous_hash is None:
        print(f"[{datetime.now()}] No se pudo obtener el estado inicial. Reintentando en {CHECK_INTERVAL}s...")
    else:
        print(f"[{datetime.now()}] Hash inicial: {previous_hash}")
        send_telegram_notification(
            f"🟢 <b>Monitor iniciado</b>\n\n"
            f"📍 Monitoreando: Valencia CF Entradas\n"
            f"⏱ Intervalo: cada {CHECK_INTERVAL} segundos\n"
            f"🔑 Hash inicial: <code>{previous_hash[:16]}...</code>"
        )
    
    check_count = 0
    
    while True:
        time.sleep(CHECK_INTERVAL)
        check_count += 1
        
        current_hash, content = get_page_hash(URL_TO_MONITOR)
        
        if current_hash is None:
            print(f"[{datetime.now()}] Check #{check_count}: Error al obtener la página")
            continue
        
        if previous_hash is None:
            # Primera vez que obtenemos la página después de un error inicial
            previous_hash = current_hash
            print(f"[{datetime.now()}] Check #{check_count}: Estado inicial establecido - Hash: {current_hash}")
            continue
        
        if current_hash != previous_hash:
            print(f"[{datetime.now()}] Check #{check_count}: ¡¡¡CAMBIO DETECTADO!!!")
            print(f"  Hash anterior: {previous_hash}")
            print(f"  Hash nuevo: {current_hash}")
            
            # Enviar notificación
            message = (
                f"🚨🚨🚨 <b>¡CAMBIO DETECTADO!</b> 🚨🚨🚨\n\n"
                f"📍 <b>Valencia CF - Entradas</b>\n"
                f"🕐 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
                f"🔗 <a href='{URL_TO_MONITOR}'>Ver página</a>\n\n"
                f"Hash anterior: <code>{previous_hash[:16]}...</code>\n"
                f"Hash nuevo: <code>{current_hash[:16]}...</code>"
            )
            send_telegram_notification(message)
            
            previous_hash = current_hash
        else:
            print(f"[{datetime.now()}] Check #{check_count}: Sin cambios")


if __name__ == "__main__":
    main()
