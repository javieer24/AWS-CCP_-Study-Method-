# Dockerfile — aws-ccp-backend (FastAPI)
# NEW, opt-in: part of the docker-compose.yml alternative to scripts/start-all.ps1.
# Does not change how this backend runs today (python -m uvicorn via start-all.ps1).

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
