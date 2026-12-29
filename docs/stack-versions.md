# Versiones del stack

Última revisión: 2026-12-29.

Reglas: versión exacta, nunca `latest`, y ninguna con menos de 7 días publicada. Las versiones se
cambian primero aquí y después en las semanas. Las semanas marcadas ⬜ pueden conservar versiones
anteriores hasta que se adapten.

## Motor

| Pieza | Referencia | Piso |
|---|---|---|
| Docker Engine | 29.10.2 | 29 |
| Docker Compose | 5.8.1 | 5 |
| buildx | 0.39.1 | — |
| BuildKit | `moby/buildkit:v0.35.2` | Solo para builders `docker-container` |

Compose pasó de la serie 2 a la 5 para no confundirse con el antiguo formato de archivo 3.x.

## Imágenes

| Imagen | Fijada | Nota |
|---|---|---|
| Alpine | `alpine:3.25.1` | |
| Ubuntu | `ubuntu:24.04` | LTS |
| Python | `python:3.14.11-slim-trixie` | |
| Node | `node:24.24.0-alpine` | LTS hasta 2028-04 |
| Go | `golang:1.26.12-alpine` | |
| PostgreSQL | `postgres:18.7-alpine` | Desde la 18, el volumen se monta en `/var/lib/postgresql` |
| Valkey | `valkey/valkey:9.2.2-alpine` | Caché y colas. Cliente de Python: `valkey==6.2.0` |
| nginx | `nginx:1.30.9-alpine` | Rama estable |
| Adminer | `adminer:5.4.2` | |
| Mailpit | `axllent/mailpit:v1.35.1` | Reemplaza a MailHog, sin versiones desde 2020 |
| Registry | `registry:3.1.1` | |
| Traefik | `traefik:v3.8.3` | Desde la semana 14 |
| distroless static | `gcr.io/distroless/static-debian13:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5` | Sin etiquetas de versión: se fija por digest (2026-11-22) |
| Docker-in-Docker | `docker:29.10.2-dind` | Laboratorio de Swarm |

## Herramientas

| Pieza | Fijada | Nota |
|---|---|---|
| uv | `ghcr.io/astral-sh/uv:0.14.0` | Con intérprete, para generar locks: `0.14.0-python3.14-trixie-slim` |
| pnpm | `ghcr.io/pnpm/pnpm:12.30.1-alpine` | Sin `-alpine` para Debian. Se copia `/opt/pnpm`; corepack no viene desde Node 25 |
| hadolint | `hadolint/hadolint:v2.17.0` | |
| Trivy | `aquasec/trivy:0.77.0` | ❌ Nunca `0.69.4`: publicada en un compromiso de la cadena de suministro |
| cosign | 3.1.7 | |

## Dependencias de los ejemplos

| Paquete | Fijada | Dónde |
|---|---|---|
| express | 5.3.0 | Semana 02, proyecto |
| prettier | 3.10.3 | Semana 02, proyecto |
| fastapi | 0.168.3 | Semana 02, práctica 05 |
| uvicorn | 0.58.0 | Semana 02, práctica 05 |
| pytest | 9.1.1 | Semana 02, práctica 05 |
| pandas | 3.1.2 | Semana 03, práctica 01 |

## Actions

| Action | Tag | SHA |
|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |

Las demás se añaden al adaptar las semanas 12 y 13.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Preparar el entorno](setup-entorno.md) | [Uso de IA](uso-de-ia.md) |
