FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y build-essential libaio1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 8002
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8002"]
