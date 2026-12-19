# Multi-stage build for production
# Stage 1: Build Stage
FROM node:20-alpine AS build

WORKDIR /app

# Copy frontend dependencies and install
COPY frontend/package*.json ./
RUN npm ci --prefer-offline

# Copy frontend source and build
COPY frontend/ .
RUN npm run build

# Stage 2: Runtime (Backend + Nginx for Frontend)
FROM python:3.12-slim AS runtime-backend

# Install system dependencies for Gunicorn and httpx
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app/backend

# Copy backend dependencies and install
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY backend/ .

# Install Gunicorn for production ASGI server
RUN pip install --no-cache-dir gunicorn

# Expose backend port
EXPOSE 8000

# Stage 3: Nginx
FROM nginx:alpine AS runtime-nginx

# Copy built frontend assets
COPY --from=build /app/dist /usr/share/nginx/html

# Custom nginx config to proxy API requests to backend
COPY docker/nginx.conf /etc/nginx/nginx.conf

# Expose frontend port
EXPOSE 80

# Stage 4: Final production image
FROM python:3.12-slim AS production

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy backend into container
COPY --from=runtime-backend /app /app

# Copy nginx config and frontend build
COPY --from=runtime-nginx /etc/nginx/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist /usr/share/nginx/html

# Create nginx directories
RUN mkdir -p /var/cache/nginx /var/log/nginx && \
    chown -R nginx:nginx /var/cache/nginx /var/log/nginx

# Install supervisor to run both nginx and gunicorn
RUN apt-get update && apt-get install -y --no-install-recommends supervisor \
    && rm -rf /var/lib/apt/lists/*

# Configure supervisord
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Expose ports
EXPOSE 80 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/healthz || exit 1

# Create non-root user
RUN useradd -m -s /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]