FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FINCH_PYTHON=python3 \
    PORT=8000

COPY requirements.txt requirements-voqalize.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir -r requirements-voqalize.txt

COPY . .
RUN mkdir -p /app/data/uploads

EXPOSE 8000

CMD ["python", "scripts/start_prod.py"]
