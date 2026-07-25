# ============================================================
# Dune Chatbot — Dockerfile
# Targets Hugging Face Spaces CPU Basic tier (2 vCPU, 16GB RAM)
# HF Spaces exposes port 7860 by default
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

# Install CPU-only PyTorch first (smaller image, avoids pulling CUDA)
RUN pip install --no-cache-dir \
    torch --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir -r requirements.txt

# ── Download spaCy model ──────────────────────────────────────
RUN python -m spacy download en_core_web_sm

# ── Pre-cache ML models at build time ─────────────────────────
# This moves cold-start latency to image build time rather than first request.
RUN python -c "\
from sentence_transformers import SentenceTransformer, CrossEncoder; \
print('Downloading embedding model...'); \
SentenceTransformer('BAAI/bge-small-en-v1.5', backend='onnx'); \
print('Downloading reranker...'); \
CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2'); \
print('Models cached successfully.')"

# ── Copy application code ─────────────────────────────────────
COPY app/ ./app/

# ── Expose port (HF Spaces default) ──────────────────────────
EXPOSE 7860

# ── Health check ─────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:7860/health').raise_for_status()"

# ── Run the API ───────────────────────────────────────────────
CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "7860", \
     "--workers", "1", \
     "--log-level", "info"]
