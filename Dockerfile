# ── Base image 
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create log file so it exists even before first run
RUN touch route_log.jsonl

# Default command — interactive CLI
# Override with: docker-compose run app python -m app.main --test
CMD ["python", "-m", "app.main"]
