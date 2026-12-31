# BiteSIze server image (Django + gunicorn). Runs the web and worker processes from Procfile.
FROM python:3.13-slim AS build
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 MAX_CONCURRENCY=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential pkg-config libjpeg-dev zlib1g-dev libfreetype6-dev libraqm-dev \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
COPY server/requirements.txt server/
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install -r requirements.txt -r server/requirements.txt \
 && /opt/venv/bin/pip check

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=bitesize_server.settings \
    DJANGO_DB_PATH=/app/data/server.sqlite3 \
    DJANGO_EDITIONS_DIR=/app/data/editions \
    PATH=/opt/venv/bin:$PATH

WORKDIR /app

# Runtime shared libraries only; native source wheels were built in the build stage.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo zlib1g libfreetype6 libraqm0 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/venv /opt/venv

COPY . .
RUN python -m scripts.check_pillow_source_pin

# collectstatic only reads settings; a throwaway key satisfies the production check.
RUN DJANGO_SECRET_KEY=collectstatic-only python server/manage.py collectstatic --noinput \
 && useradd --create-home --uid 1000 app \
 && mkdir -p /app/data \
 && chown app:app /app/data

USER app

EXPOSE 8000

CMD ["gunicorn", "--chdir", "server", "bitesize_server.wsgi", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
