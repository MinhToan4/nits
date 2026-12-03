# NITS job server (GPU). UNTESTED on a real GPU host yet - validate on the target machine first.
# Models are NOT baked in: mount them as volumes (see docker-compose.yml).
FROM nvidia/cuda:12.8.1-cudnn-runtime-ubuntu24.04
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip python3-venv libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt requirements-server.txt ./
# ONE onnxruntime build only: the GPU one (the CPU wheel would shadow it).
RUN python3 -m venv /venv && /venv/bin/pip install --no-cache-dir \
      $(grep -v -e '^mediapipe' -e '^onnxruntime' -e '^#' requirements.txt) \
      -r requirements-server.txt "onnxruntime-gpu[cuda,cudnn]" onnx onnxconverter-common
COPY src ./src
ENV PATH=/venv/bin:$PATH POSE_DEVICE=cuda POSE_MODE=performance POSE_FP16=0 \
    POSE_WEIGHTS_DIR=/models/pose NITS_DATA_DIR=/data
EXPOSE 8000
CMD ["uvicorn", "src.server.app:app", "--host", "0.0.0.0", "--port", "8000"]
