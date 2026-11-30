# ==============================================================================
# TicketDesk Application Production Dockerfile
# ==============================================================================
# Base Image: Official Python 3.12 Slim (Debian Bookworm)
# Security: Runs as unprivileged non-root user 'ticketdesk'
# ==============================================================================

FROM python:3.12-slim

# Prevent Python from writing .pyc files and enable unbuffered output logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app:/app/app"

# Install curl for health check probe and clean apt cache
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create a dedicated non-root system user and group
RUN groupadd -g 1000 ticketdesk && \
    useradd -u 1000 -g ticketdesk -s /bin/bash -m ticketdesk

# Set application working directory
WORKDIR /app

# Copy dependency manifest first to leverage Docker build cache
COPY app/requirements.txt /app/app/requirements.txt

# Install production dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/app/requirements.txt

# Copy application source code
COPY app /app/app

# Ensure uploads directory exists and permissions belong to non-root user
RUN mkdir -p /app/app/uploads && \
    chown -R ticketdesk:ticketdesk /app

# Switch to unprivileged non-root user
USER ticketdesk

# Expose default HTTP application port
EXPOSE 8000

# Container health check probe for orchestration (Docker Compose / ECS / Kubernetes)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Launch production ASGI server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

