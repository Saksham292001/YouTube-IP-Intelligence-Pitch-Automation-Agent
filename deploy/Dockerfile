# Production-ready Google Cloud Run Dockerfile (zero mandatory external deps!)
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=8080

COPY pyproject.toml README.md ./
COPY src ./src
COPY sql ./sql
COPY hadoop ./hadoop
COPY bigquery ./bigquery
COPY data ./data

RUN pip install --no-cache-dir -e . && \
    python -m youtube_ip_agent.cli run-all --source dummy --outputs all

EXPOSE 8080

CMD ["python", "-m", "youtube_ip_agent.cli", "serve"]
