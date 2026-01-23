FROM python:3.11-slim

WORKDIR /app


RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*


COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY . .

RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app


ENV TRANSFORMERS_CACHE=/app/.cache/huggingface
ENV HF_HOME=/app/.cache/huggingface


RUN mkdir -p /app/.cache/huggingface && \
    chown -R appuser:appuser /app/.cache

USER appuser

EXPOSE 8000

CMD ["python", "app/main.py"]