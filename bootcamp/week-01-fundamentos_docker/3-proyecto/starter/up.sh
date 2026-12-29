#!/usr/bin/env bash
# Levanta el entorno completo. Escribe tú cada docker run y comenta para qué sirve cada opción.
set -euo pipefail
cd "$(dirname "$0")"

# Empieza siempre de cero: los nombres quedan libres y los datos anteriores se pierden.
./down.sh

# TODO 1: crea la red propia s01-net

# TODO 2: arranca s01-db con postgres:18.7-alpine, en s01-net, con límite de memoria
#         y con las variables POSTGRES_USER, POSTGRES_PASSWORD y POSTGRES_DB

# TODO 3: arranca s01-cache con valkey/valkey:9.2.2-alpine, en s01-net y con límite de memoria

# TODO 4: arranca s01-admin con adminer:5.4.2, en s01-net, publicado en 127.0.0.1:8081

# TODO 5: arranca s01-web con nginx:1.30.9-alpine, en s01-net, publicado en 127.0.0.1:8080,
#         y copia dentro web/index.html con docker cp

# TODO 6: espera a que la base acepte conexiones, con un máximo de 30 intentos.
#         Si no llega a responder, muestra sus logs y termina con exit 1

# TODO 7: carga db/schema.sql en la base con docker exec -i y psql
