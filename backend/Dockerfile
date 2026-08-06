# ============================================================
# Dune Chatbot — Dockerfile
# Prepared for Snapdeploy.dev deployment
# ============================================================

FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and buffer stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    # Cache directory for HF models inside the container
    HF_HOME=/app/.cache/huggingface \
    # Use CPU-only PyTorch (no CUDA, saves ~2GB image size)
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps for pdfplumber / pymupdf
RUN apt-get update && apt-get install -y --no-install-recommends \
        libmupdf-dev \
        libfreetype6-dev \
        libharfbuzz-dev \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# ── Install Python deps ──────────────────────────────────────
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# ── Download spaCy model ──────────────────────────────────────
RUN python -m spacy download en_core_web_sm

# ── Copy application code ─────────────────────────────────────
COPY . .

# ── Expose port ───────────────────────────────────────────────
EXPOSE 8000

# ── Health check ─────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health').raise_for_status()"

# ── Run the API & Voice Agent ─────────────────────────────────
CMD ["python", "run.py"]
