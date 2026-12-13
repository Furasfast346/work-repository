FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home app && mkdir -p /data && chown app:app /data
COPY rag ./rag
USER app
ENV INDEX_PATH=/data/knowledge.sqlite3 PYTHONUNBUFFERED=1
CMD ["uvicorn", "rag.api:factory", "--factory", "--host", "0.0.0.0", "--port", "8000"]
