FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/tmp/hf_cache \
    OMP_NUM_THREADS=2

# Install CPU-only PyTorch wheel (~200MB vs 2.5GB CUDA wheel) for HF Free CPU Basic ($0)
RUN pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    torch \
    transformers>=4.51.0 \
    peft>=0.15.0 \
    accelerate>=1.0.0 \
    fastapi>=0.115.0 \
    uvicorn>=0.32.0 \
    pydantic>=2.0.0

COPY app.py /app/app.py
COPY adapter /app/adapter

EXPOSE 7860

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
