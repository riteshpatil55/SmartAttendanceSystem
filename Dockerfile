FROM python:3.11-slim

# Install system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

ENV PORT=5001
EXPOSE 5001

CMD ["gunicorn", "-b", "0.0.0.0:5001", "voice_verifier:app", "--workers", "1", "--threads", "4"]
