FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml README.md ./
COPY src src
RUN pip install --no-cache-dir --no-deps .
COPY scripts/create_db.py scripts/create_db.py
COPY data/raw data/raw
COPY models models

RUN useradd --no-create-home api
USER api
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "futurisys_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
