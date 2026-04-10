# Stage 1 — builder
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2 — runtime
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY src/ src/
RUN useradd --no-create-home appuser && chown -R appuser /app
USER appuser
ENTRYPOINT ["python", "-m", "src.main"]