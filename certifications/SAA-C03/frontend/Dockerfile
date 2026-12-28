# Dockerfile — aws-saa-frontend (Vite/React dev server)
# NEW, opt-in: part of the docker-compose.yml alternative to scripts/start-all.ps1.
# Runs the same Vite dev server start-all.ps1 uses (npm run dev), just containerized.

FROM node:20-slim

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

EXPOSE 5174

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5174"]
