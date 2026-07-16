# Use official Python image
FROM python:3.12-slim

# Prevent Python from buffering logs
ENV PYTHONUNBUFFERED=1

# Working directory
WORKDIR /app

# Install system packages
RUN apt-get update && apt-get install -y && apt-get install -y wget \
    openssh-client \ 
    gcc \
    && rm -rf /var/lib/apt/lists/*

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
CMD wget --quiet --tries=1 --spider http://localhost:8000/health || exit 1

# Copy requirements first (better Docker caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Create required folders
RUN mkdir -p \
    output \
    uploads \
    logs \
    history

# Expose Gunicorn port
EXPOSE 8000

# Start Gunicorn
CMD ["gunicorn", "-c", "gunicorn.conf.py", "app:app"]

