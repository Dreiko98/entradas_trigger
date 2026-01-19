# 🦇 Monitor de Entradas Valencia CF

Script que monitorea la página de entradas del Valencia CF y te avisa via Telegram cuando hay cambios.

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
En el servidor, crea el archivo `.env` con tus datos:
```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## 🚀 Despliegue en el Servidor

### Paso 1: Copiar archivos al servidor
```bash
scp -r ./* germanmallo@100.87.242.53:~/valencia-monitor/
```

### Paso 2: Conectar al servidor
```bash
ssh germanmallo@100.87.242.53
# Contraseña: 0301
```

### Paso 3: Ir a la carpeta y crear .env
```bash
cd ~/valencia-monitor
nano .env
# Pegar las variables de Telegram y guardar (Ctrl+X, Y, Enter)
```

### Paso 4: Construir y ejecutar
```bash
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

# Reconstruir después de cambios
docker-compose up -d --build
```

## ⚙️ Configuración adicional

Puedes modificar el intervalo de chequeo en `docker-compose.yml`:
- `CHECK_INTERVAL=30` - cada 30 segundos
- `CHECK_INTERVAL=60` - cada 1 minuto (default)
- `CHECK_INTERVAL=300` - cada 5 minutos

## 🔔 Notificaciones que recibirás

1. **Al iniciar**: Confirmación de que el monitor está activo
2. **Cuando hay cambios**: Alerta inmediata con enlace a la página

## ❓ Troubleshooting

**El bot no envía mensajes:**
- Asegúrate de haber iniciado una conversación con tu bot (búscalo y envía /start)
- Verifica que el token y chat_id sean correctos

**Error de conexión:**
- Comprueba que el servidor tiene acceso a internet
- Verifica que Docker está corriendo: `sudo systemctl status docker`
