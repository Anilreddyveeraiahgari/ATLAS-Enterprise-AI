FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/srv/backend

WORKDIR /srv

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt \
    && useradd -r -u 10001 atlas \
    && mkdir -p /srv/data/chroma \
    && chown -R atlas:atlas /srv/data

COPY backend/app ./backend/app
COPY frontend ./frontend

USER atlas

EXPOSE 8000

CMD ["sh", "-c", "exec uvicorn app.main:app --app-dir /srv/backend --host 0.0.0.0 --port ${PORT:-8000}"]