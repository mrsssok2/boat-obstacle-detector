# The model service: CPU only, onnxruntime, no PyTorch.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY boatdet boatdet
COPY service service
COPY models models
RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "8000"]
