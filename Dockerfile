FROM python:3.11-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y build-essential curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

# Healthy defaults
ENV USE_WEBHOOK=1 PORT=8080 LISTEN_ADDR=0.0.0.0 URL_PATH=/tg/webhook

EXPOSE 8080

# The app will run Alembic migrations on start via entrypoint
CMD ["bash", "-lc", "alembic upgrade head && uvicorn app.web:fastapi_app --host 0.0.0.0 --port ${PORT}"]
