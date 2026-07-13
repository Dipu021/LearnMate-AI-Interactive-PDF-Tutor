FROM python:3.13-slim

# Prevent Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# Print logs immediately
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first (better Docker cache)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Render provides the PORT environment variable
EXPOSE 10000

CMD ["sh", "-c", "uvicorn src.app_realtime:app --host 0.0.0.0 --port ${PORT:-10000}"]