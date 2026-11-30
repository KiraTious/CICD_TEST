# syntax=docker/dockerfile:1

# ---- этап 1: ставим зависимости (кэшируется, пока requirements.txt не менялся)
FROM python:3.13-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- этап 2: финальный образ, только нужное для запуска
FROM python:3.13-slim
ARG GIT_SHA=dev
ENV APP_VERSION=${GIT_SHA} \
    DB_PATH=/data/taskboard.db \
    PYTHONUNBUFFERED=1

# запускаем не от root
RUN useradd --system --uid 10001 --no-create-home app \
    && mkdir /data && chown app /data

COPY --from=builder /install /usr/local
WORKDIR /srv
COPY app ./app
COPY wsgi.py .

USER 10001
VOLUME /data
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://localhost:8000/healthz', timeout=2)"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "wsgi:app"]
