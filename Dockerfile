# Multi-stage Dockerfile for GenAI Research Assistant

# Stage 1: Builder
FROM python:3.10-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.10-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libssl-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Set PATH
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app:$PYTHONPATH

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p mlruns models outputs

# Environment variables
ENV MLFLOW_TRACKING_URI=http://localhost:5000
ENV PYTHONUNBUFFERED=1

# Expose ports
EXPOSE 8501  # Streamlit
EXPOSE 5000  # MLflow tracking

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from genai_research_assistant.summarizer import Summarizer; print('OK')" || exit 1

# Default command: Streamlit Summarizer UI
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
