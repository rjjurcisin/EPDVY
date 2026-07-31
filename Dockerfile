FROM python:3.11-slim

# Install ffmpeg, nodejs (for yt-dlp JS challenges), and system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    nodejs \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Install deno (lightweight JS runtime for yt-dlp challenge solving)
RUN curl -fsSL https://deno.land/install.sh | sh && \
    cp /root/.deno/bin/deno /usr/local/bin/deno

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir "yt-dlp[default]"

# Copy application files
COPY . .

# Expose port
EXPOSE 8000

# Run gunicorn server with long timeout for long extractions
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--timeout", "3600", "app:app"]
