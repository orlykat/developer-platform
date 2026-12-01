FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install \
       --no-cache-dir \
       -r requirements.txt


FROM python:3.12-slim AS runtime

RUN apt-get update \
    && apt-get install -y --only-upgrade libzstd1 \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN groupadd --gid 10001 app \
    && useradd --uid 10001 \
       --gid 10001 \
       --no-create-home app

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

COPY --chown=10001:10001 main.py .

USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]