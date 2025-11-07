#!/bin/bash
set -e

echo "Parando e removendo containers existentes..."
docker rm -f ningi_api ningi_db 2>/dev/null || true

echo "Removendo volumes antigos do Postgres..."
docker volume rm ningi_db_data 2>/dev/null || true

echo "Criando network Docker..."
docker network create ningi_network 2>/dev/null || true

echo "Rodando o container do Postgres..."
docker run -d \
  --name ningi_db \
  --network ningi_network \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=ningi_db \
  -v ningi_db_data:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:17

echo "Construindo a imagem da API..."
docker build -t ningi_app .

echo "Rodando o container da API..."
docker run -d \
  --name ningi_api \
  --network ningi_network \
  -e DB_HOST=ningi_db \
  -e DB_PORT=5432 \
  -e DB_USER=postgres \
  -e DB_PASSWORD=postgres \
  -e DB_DB=ningi_db \
  -p 8080:8080 \
  ningi_app

echo "Aguardando o Postgres iniciar..."
until docker exec ningi_db pg_isready -U postgres > /dev/null 2>&1; do
  sleep 1
done

echo "Banco pronto! API rodando em http://localhost:8080"
