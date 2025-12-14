# ============================================
# STAGE 1: Builder - Compilar dependencias
# ============================================
FROM python:3.12-slim as builder

WORKDIR /app

# Instalar dependencias del sistema necesarias para compilar paquetes
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements y instalar dependencias en directorio local
COPY requirements.txt .
RUN pip install --user --no-cache-dir --upgrade pip && \
    pip install --user --no-cache-dir -r requirements.txt

# ============================================
# STAGE 2: Runtime - Imagen final optimizada
# ============================================
FROM python:3.12-slim

WORKDIR /app

# Crear usuario no-root para seguridad
RUN useradd -m -u 1000 habittrack && \
    chown -R habittrack:habittrack /app

# Instalar solo librerías runtime necesarias (no compiladores)
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar dependencias de Python desde builder
COPY --from=builder --chown=habittrack:habittrack /root/.local /home/habittrack/.local

# Asegurar que scripts en .local están en PATH
ENV PATH=/home/habittrack/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Copiar código de la aplicación
COPY --chown=habittrack:habittrack . .

# Cambiar a usuario no-root
USER habittrack

# Exponer puerto
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando para iniciar la aplicación
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
