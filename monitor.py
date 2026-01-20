#!/usr/bin/env python3
"""
Monitor de entradas Valencia CF vs Athletic Club de Bilbao
Detecta cuando las entradas estén A LA VENTA (con botón de compra)
"""

import re
import time
import os
import requests
import threading
from datetime import datetime

# Configuración
URL_TO_MONITOR = "https://www.valenciacf.com/entradas"
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 60))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}

# Estado global
current_status = {
    "tickets_on_sale": False,
    "match_visible": False,
    "last_check": None,
    "check_count": 0,
    "ticket_url": None,
}
last_update_id = 0


def get_page_content(url):
    """Obtiene el contenido de la página"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"[{datetime.now()}] Error al obtener la página: {e}")
        return None


def check_athletic_tickets(content):
    """
    Busca el partido del Athletic y verifica si tiene botón de compra.
    """
    # Patrón para capturar cada partido con su sección de links
    pattern = r'<div class="card-game\s*">(.*?)<div class="card-game__links">(.*?)</div>'
    matches = re.findall(pattern, content, re.DOTALL)
    
    match_visible = False
    tickets_on_sale = False
    ticket_url = None
    
    for teams_section, links_section in matches:
        # Verificar si este es el partido del Athletic
        if "athletic" in teams_section.lower():
            match_visible = True
            
            # Verificar si tiene enlaces de compra de entradas
            if "entradas.valenciacf.com" in links_section:
                tickets_on_sale = True
                # Extraer URL de compra (el normal, no VIP)
                url_match = re.search(r'href="(https://entradas\.valenciacf\.com/valenciacf_webservices/[^"]+)"', links_section)
                if url_match:
                    ticket_url = url_match.group(1)
                else:
                    # Si no hay webservices, buscar cualquier enlace
                    url_match = re.search(r'href="(https://entradas\.valenciacf\.com/[^"]+)"', links_section)
                    if url_match:
                        ticket_url = url_match.group(1)
            break
    
    return {
        "match_visible": match_visible,
        "tickets_on_sale": tickets_on_sale,
        "ticket_url": ticket_url
    }


def send_telegram_notification(message):
    """Envía notificación via Telegram"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"[{datetime.now()}] Telegram no configurado.")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as e:
        print(f"[{datetime.now()}] Error enviando notificación: {e}")
        return False


def init_telegram_offset():
    """Obtiene el último update_id para no procesar mensajes viejos"""
    global last_update_id
    
    if not TELEGRAM_BOT_TOKEN:
        return
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        if data.get("ok") and data.get("result"):
            updates = data["result"]
            if updates:
                last_update_id = updates[-1]["update_id"]
    except Exception:
        pass


def get_telegram_updates():
    """Obtiene los mensajes nuevos del bot"""
    global last_update_id
    
    if not TELEGRAM_BOT_TOKEN:
        return []
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    params = {"offset": last_update_id + 1, "timeout": 1}
    
    try:
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data.get("ok") and data.get("result"):
            updates = data["result"]
            if updates:
                last_update_id = updates[-1]["update_id"]
            return updates
    except Exception:
        pass
    
    return []


def handle_commands():
    """Procesa los comandos recibidos en Telegram"""
    updates = get_telegram_updates()
    
    for update in updates:
        if "message" not in update:
            continue
            
        message = update["message"]
        text = message.get("text", "").lower().strip()
        chat_id = message["chat"]["id"]
        
        if str(chat_id) != TELEGRAM_CHAT_ID:
            continue
        
        if text in ["/estado", "/status", "estado"]:
            send_status_report()
        elif text in ["/start", "start"]:
            send_telegram_notification(
                "🦇 <b>Bot activo</b>\n\n"
                "Comandos:\n"
                "• /estado - Ver estado actual\n\n"
                "Te avisaré cuando las entradas del Athletic estén A LA VENTA 🦁"
            )


def send_status_report():
    """Envía el reporte de estado actual - hace scrape EN TIEMPO REAL"""
    print(f"[{datetime.now()}] 📱 Comando /estado recibido - scrapeando ahora...")
    
    # Hacer scrape en tiempo real
    content = get_page_content(URL_TO_MONITOR)
    
    if not content:
        send_telegram_notification(
            "⚠️ <b>Error</b>\n\n"
            "No se pudo acceder a la página de entradas.\n"
            "Intentalo de nuevo en unos segundos."
        )
        return
    
    result = check_athletic_tickets(content)
    now = datetime.now().strftime('%H:%M:%S')
    
    if result["tickets_on_sale"]:
        ticket_link = result["ticket_url"] or URL_TO_MONITOR
        message = (
            "🚨🚨🚨 <b>¡ENTRADAS A LA VENTA!</b> 🚨🚨🚨\n\n"
            f"🦇 <b>Valencia CF vs Athletic Club</b> 🦁\n\n"
            f"🔗 <a href='{ticket_link}'>¡COMPRAR AHORA!</a>\n\n"
            f"⏰ Consultado: {now}"
        )
    elif result["match_visible"]:
        message = (
            "📊 <b>Estado Actual</b>\n\n"
            "🦇 Valencia CF vs Athletic Club 🦁\n\n"
            "👀 Partido visible: <b>SÍ</b>\n"
            "🎟 Entradas a la venta: <b>NO</b>\n\n"
            f"⏰ Consultado: {now}\n\n"
            "Te avisaré cuando salgan a la venta 🔔"
        )
    else:
        message = (
            "📊 <b>Estado Actual</b>\n\n"
            "🦇 Valencia CF vs Athletic Club 🦁\n\n"
            "👀 Partido visible: <b>NO</b>\n"
            "🎟 Entradas a la venta: <b>NO</b>\n\n"
            f"⏰ Consultado: {now}\n\n"
            "Te avisaré cuando salgan a la venta 🔔"
        )
    
    send_telegram_notification(message)


def monitor_loop():
    """Loop principal de monitoreo"""
    global current_status
    already_notified = False
    
    while True:
        current_status["check_count"] += 1
        current_status["last_check"] = datetime.now()
        
        content = get_page_content(URL_TO_MONITOR)
        
        if content:
            result = check_athletic_tickets(content)
            current_status["match_visible"] = result["match_visible"]
            current_status["tickets_on_sale"] = result["tickets_on_sale"]
            current_status["ticket_url"] = result["ticket_url"]
            
            if result["tickets_on_sale"]:
                print(f"[{datetime.now()}] 🎟️ ¡ENTRADAS A LA VENTA!")
                
                if not already_notified:
                    ticket_link = result["ticket_url"] or URL_TO_MONITOR
                    send_telegram_notification(
                        "🚨🚨🚨 <b>¡ENTRADAS ATHLETIC A LA VENTA!</b> 🚨🚨🚨\n\n"
                        "🦇 <b>Valencia CF vs Athletic Club</b> 🦁\n\n"
                        "🎟️ ¡Ya puedes comprar las entradas!\n\n"
                        f"🔗 <a href='{ticket_link}'>¡COMPRAR AHORA!</a>\n\n"
                        f"⏰ Detectado: {datetime.now().strftime('%H:%M:%S')}"
                    )
                    already_notified = True
            elif result["match_visible"]:
                print(f"[{datetime.now()}] Check #{current_status['check_count']}: Partido visible, sin entradas aún")
                already_notified = False
            else:
                print(f"[{datetime.now()}] Check #{current_status['check_count']}: Partido no visible")
                already_notified = False
        
        time.sleep(CHECK_INTERVAL)


def command_loop():
    """Loop para escuchar comandos de Telegram"""
    while True:
        handle_commands()
        time.sleep(2)


def main():
    print("=" * 60)
    print("🦇 MONITOR ENTRADAS VALENCIA CF vs ATHLETIC CLUB 🦁")
    print("=" * 60)
    print(f"URL: {URL_TO_MONITOR}")
    print(f"Intervalo: {CHECK_INTERVAL} segundos")
    print(f"Telegram: {'Sí' if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID else 'No'}")
    print("=" * 60)
    print("Buscando: Botón de compra para partido del Athletic")
    print("Comando Telegram: /estado")
    print("=" * 60)
    
    init_telegram_offset()
    
    send_telegram_notification(
        "🟢 <b>Monitor iniciado</b>\n\n"
        "🦇 Valencia CF vs Athletic Club 🦁\n\n"
        "🔍 Buscando: Botón de compra de entradas\n"
        "📝 Escribe /estado para consultar"
    )
    
    monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
    monitor_thread.start()
    
    command_loop()


if __name__ == "__main__":
    main()
