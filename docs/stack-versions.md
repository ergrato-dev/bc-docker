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
| Redis | `redis:8.12.2-alpine` | |
| nginx | `nginx:1.30.9-alpine` | Rama estable |
| Adminer | `adminer:5.4.2` | |
| Mailpit | `axllent/mailpit:v1.35.1` | Reemplaza a MailHog, sin versiones desde 2020 |
| Registry | `registry:3.1.1` | |
| Traefik | `traefik:v3.8.3` | Desde la semana 14 |
| Docker-in-Docker | `docker:29.10.2-dind` | Laboratorio de Swarm |

## Herramientas

| Pieza | Fijada | Nota |
|---|---|---|
| uv | `ghcr.io/astral-sh/uv:0.14.0` | |
| hadolint | `hadolint/hadolint:v2.17.0` | |
| Trivy | `aquasec/trivy:0.77.0` | ❌ Nunca `0.69.4`: publicada en un compromiso de la cadena de suministro |
| cosign | 3.1.7 | |

## Actions

| Action | Tag | SHA |
|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |

Las demás se añaden al adaptar las semanas 12 y 13.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Preparar el entorno](setup-entorno.md) | [Uso de IA](uso-de-ia.md) |
