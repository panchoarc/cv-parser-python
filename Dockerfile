# -------- Builder --------
FROM python:3.11-slim-bookworm AS builder

WORKDIR /app

ENV DEBIAN_FRONTEND=noninteractive

# Instala uv
RUN pip install --no-cache-dir uv

# Copia solo dependencias (mejor cache)
COPY pyproject.toml uv.lock ./

# Instala deps SIN dev + limpia basura
RUN uv sync --frozen --no-dev && \
    find /app/.venv -type d -name "__pycache__" -exec rm -rf {} + && \
    find /app/.venv -type f -name "*.pyc" -delete

# -------- Runtime --------
FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive

# Usuario seguro sin shell
RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin appuser

WORKDIR /app

# Copia entorno virtual optimizado
COPY --from=builder /app/.venv /opt/venv

# Copia app con permisos correctos
COPY --chown=appuser:appuser app ./app

# Solo esta carpeta es escribible
RUN mkdir -p /app/uploads && chown -R appuser:appuser /app/uploads

# Variables de entorno seguras
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH=/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

USER 10001

EXPOSE 8000

# Más directo (evita python -m)
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]