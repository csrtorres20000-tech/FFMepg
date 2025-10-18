# 1. Empezamos con una imagen oficial de Python
FROM python:3.10-slim

# 2. Establecemos un directorio de trabajo dentro del contenedor
WORKDIR /app

# 3. Instalamos FFmpeg y fuentes para el texto
#    ¡Importante! Necesitamos fuentes para que el filtro "drawtext" funcione
RUN apt-get update && \
    apt-get install -y ffmpeg fonts-liberation && \
    rm -rf /var/lib/apt/lists/*

# 4. Copiamos el archivo de dependencias de Python
COPY requirements.txt .

# 5. Instalamos las dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copiamos el resto de nuestro código (la app.py)
COPY . .

# 7. Exponemos el puerto 5000 (el que usará nuestro servidor)
EXPOSE 5000

# 8. El comando para iniciar el servidor cuando el contenedor arranque
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]