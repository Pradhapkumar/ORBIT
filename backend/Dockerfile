FROM python:3.12-slim

WORKDIR /app

# Install system dependencies needed for compiling some python packages if any
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Download the spacy model in the image
RUN python -m spacy download en_core_web_sm || echo "Skipping spaCy download, will use fallback regex matching"

COPY . .

EXPOSE 8000

# Run FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
