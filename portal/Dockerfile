# Dockerfile — portal (static entry point)
# NEW, opt-in: part of the docker-compose.yml alternative to scripts/start-all.ps1.
# Serves portal/ exactly like `python -m http.server 3000` does in start-all.ps1 —
# same files, same port, just containerized. Never serves the repo root (which holds
# real .env secrets) — only this portal/ folder is copied into the image.

FROM python:3.11-slim

WORKDIR /srv/portal

COPY . .

EXPOSE 3000

CMD ["python", "-m", "http.server", "3000"]
