
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup && \
    useradd --system --gid appgroup \
    --create-home appuser

COPY --chown=appuser:appgroup app.py .
COPY --chown=appuser:appgroup api_client.py .
COPY --chown=appuser:appgroup datasets/ ./datasets/
COPY --chown=appuser:appgroup .streamlit/ ./.streamlit/

USER appuser

EXPOSE 8501

CMD ["python", "-m", "streamlit", "run", "app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501"]
