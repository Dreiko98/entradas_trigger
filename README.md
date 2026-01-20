# 🦇 Monitor Entradas Valencia CF vs Athletic Club 🦁

Monitor automático que detecta cuando aparecen las entradas del partido **Valencia CF vs Athletic Club de Bilbao** y te notifica por Telegram.

## 📋 Configuración de Telegram (5 minutos)

### 1. Crear un Bot de Telegram
1. Abre Telegram y busca **@BotFather**
2. Envía el comando `/newbot`
3. Sigue las instrucciones (nombre del bot, username, etc.)
4. **Guarda el token** que te da (algo como `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Obtener tu Chat ID
1. Busca **@userinfobot** en Telegram
2. Envía `/start`
3. Te responderá con tu **ID** (un número como `123456789`)

### 3. Crear archivo .env
```bash
cp .env.example .env
```

Edita `.env` con tus datos:
```env
CHECK_INTERVAL=60
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## 🚀 Ejecución Local (pruebas)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python monitor.py
```

## 🐳 Despliegue con Docker

### Local:
```bash
docker-compose up -d --build
```

### En servidor remoto:
```bash
# 1. Copiar archivos
scp -r ./* usuario@tu-servidor:~/valencia-monitor/

# 2. Conectar y ejecutar
ssh usuario@tu-servidor
cd ~/valencia-monitor
cp .env.example .env
nano .env  # Rellenar credenciales
docker-compose up -d --build
```

## 📊 Comandos útiles

```bash
# Ver logs en tiempo real
docker-compose logs -f

# Ver estado del contenedor
docker-compose ps

# Parar el monitor
docker-compose down

# Reiniciar el monitor
docker-compose restart
```

## ⚙️ Configuración

Puedes modificar el intervalo de chequeo en `.env`:
- `CHECK_INTERVAL=30` - cada 30 segundos (más agresivo)
- `CHECK_INTERVAL=60` - cada 1 minuto (recomendado)
- `CHECK_INTERVAL=300` - cada 5 minutos

## 🔔 Notificaciones

1. **Al iniciar**: Confirmación de que el monitor está activo
2. **Cuando detecta Athletic**: 🚨 Alerta inmediata con enlace directo a comprar

## ❓ Troubleshooting

**El bot no envía mensajes:**
- Asegúrate de haber iniciado una conversación con tu bot (búscalo y envía /start)
- Verifica que el token y chat_id sean correctos

**Error de conexión:**
- Comprueba que tienes acceso a internet
- Verifica que Docker está corriendo: `sudo systemctl status docker`

---
**Amunt Valencia! 🦇**
