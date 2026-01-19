# Dockerfile para el monitor de entradas Valencia CF
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Copiar requirements e instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el script
COPY monitor.py .

# Variables de entorno por defecto
ENV CHECK_INTERVAL=60
ENV TELEGRAM_BOT_TOKEN=""
ENV TELEGRAM_CHAT_ID=""

# Ejecutar el monitor
CMD ["python", "-u", "monitor.py"]
