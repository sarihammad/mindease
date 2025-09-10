FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy requirements first for better caching
COPY rasa/requirements.txt /app/rasa/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r /app/rasa/requirements.txt

# Copy application code
COPY . /app

# Create necessary directories
RUN mkdir -p /app/data /app/logs /app/saved

# Expose port
EXPOSE 5005

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5005/status || exit 1

# Run Rasa server
CMD ["rasa", "run", "--enable-api", "--endpoints", "rasa/endpoints.yml", "--credentials", "rasa/credentials.yml", "--port", "5005", "--cors", "*"]
