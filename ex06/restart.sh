#!/bin/bash
set -e

# =======================
# Configurações
# =======================
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ningi_db
POSTGRES_CONTAINER=ningi_db
API_CONTAINER=ningi_api
NETWORK=ningi_network
DB_DATA_VOLUME=ningi_db_data
API_IMAGE=ningi_app

# =======================
# Parar e remover containers existentes
# =======================
echo "Parando e removendo containers existentes..."
docker rm -f $API_CONTAINER $POSTGRES_CONTAINER 2>/dev/null || true

echo "Removendo volumes antigos do Postgres..."
docker volume rm $DB_DATA_VOLUME 2>/dev/null || true

# =======================
# Criar network
# =======================
docker network create $NETWORK 2>/dev/null || true

# =======================
# Rodar Postgres
# =======================
echo "Rodando o container do Postgres..."
docker run -d \
  --name $POSTGRES_CONTAINER \
  --network $NETWORK \
  -e POSTGRES_USER=$POSTGRES_USER \
  -e POSTGRES_PASSWORD=$POSTGRES_PASSWORD \
  -e POSTGRES_DB=$POSTGRES_DB \
  -v $DB_DATA_VOLUME:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:17

# =======================
# Esperar Postgres iniciar
# =======================
echo "Aguardando o Postgres iniciar..."
until docker exec $POSTGRES_CONTAINER pg_isready -U $POSTGRES_USER > /dev/null 2>&1; do
  sleep 1
done
echo "Postgres pronto!"

# =======================
# Construir API
# =======================
echo "Construindo a imagem da API..."
docker build -t $API_IMAGE .

# =======================
# Rodar API
# =======================
echo "Rodando o container da API..."
docker run -d \
  --name $API_CONTAINER \
  --network $NETWORK \
  -e DB_HOST=$POSTGRES_CONTAINER \
  -e DB_PORT=5432 \
  -e DB_USER=$POSTGRES_USER \
  -e DB_PASSWORD=$POSTGRES_PASSWORD \
  -e DB_NAME=$POSTGRES_DB \
  -p 8080:8080 \
  $API_IMAGE

echo "API rodando em http://localhost:8080"
