# Imagen base de Python
FROM python:3.13-slim

# Establecer variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivo de dependencias
COPY requirements.txt /app/

# Instalar dependencias de Python
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copiar el proyecto
COPY . /app/

# Crear directorios necesarios
RUN mkdir -p /app/staticfiles /app/media

# Dar permisos de ejecución al script de entrada
RUN chmod +x /app/entrypoint.sh

# Exponer el puerto
EXPOSE 8000

# Script de entrada
ENTRYPOINT ["/app/entrypoint.sh"]

# Comando por defecto (producción): gunicorn en el puerto que asigne el host.
# En local, docker-compose sobreescribe este comando con runserver.
CMD gunicorn PagosGastos.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2
