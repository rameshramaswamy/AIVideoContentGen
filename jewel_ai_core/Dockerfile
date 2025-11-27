# STAGE 1: Builder (Compiles dependencies)
FROM python:3.9-slim as builder

WORKDIR /app

# Install system build dependencies (needed for Postgres/Pillow)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# STAGE 2: Runner (Lightweight Production Image)
FROM python:3.9-slim

WORKDIR /app

# Install Runtime libraries only (libpq for Postgres)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from Builder stage
COPY --from=builder /root/.local /root/.local

# Ensure scripts are in PATH
ENV PATH=/root/.local/bin:$PATH

# Copy Application Code
COPY . .

# Set non-root user for security
RUN useradd -m appuser
USER appuser

# Run Command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]