#!/bin/bash
set -e

# ================== Configuração do Banco ==================
DB_HOST=${DB_HOST:-localhost}      # Usa localhost se não for passado
DB_PORT=${DB_PORT:-5432}
DB_USER=${DB_USER:-postgres}
DB_PASSWORD=${DB_PASSWORD:-postgres}
DB_DB=${DB_DB:-ningi_db}

echo "=== Configurações ==="
echo "DB_HOST=$DB_HOST"
echo "DB_PORT=$DB_PORT"
echo "DB_USER=$DB_USER"
echo "DB_DB=$DB_DB"
echo "===================="

# ================== Espera o Postgres ==================
echo "Aguardando o Postgres em $DB_HOST:$DB_PORT..."
until PGPASSWORD=$DB_PASSWORD psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_DB" -c '\l' > /dev/null 2>&1; do
  echo "Banco ainda não disponível. Tentando novamente em 2s..."
  sleep 2
done

echo "Banco pronto! Conexão testada com sucesso."

# ================== Inicia a API ==================
echo "Iniciando a API..."
exec uvicorn api:app --host 0.0.0.0 --port 8080 --reload
