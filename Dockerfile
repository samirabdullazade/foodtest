FROM python:3.11-slim

WORKDIR /app

# Sistem kitabxanalarının (SQLite və kompilyator mühitinin) yazılması
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Pinned requirements köçürülməsi və yüklənməsi
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kursun AI modulunu və bizim yazdığımız SE arxitekturasını konteynerə yığırıq
COPY ai/ ./ai/
COPY src/ ./src/
COPY data/ ./data/
COPY .env .

# FastAPI Web Server portunun kənara açılması
EXPOSE 8000

# Konteyner işə düşəndə avtomatik olaraq API Serveri başladır
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
