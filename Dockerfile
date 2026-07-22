FROM python:3.11-slim

# Install ffmpeg and system dependencies required by yt-dlp & whisper
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port
EXPOSE 8000

# Run gunicorn server with long timeout for long extractions
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--timeout", "3600", "app:app"]
