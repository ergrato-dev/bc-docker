# Auditoría de `bc-docker` — 2026-12-29

Alcance: completitud, pertinencia, seguridad, extensión, actualidad y gobernanza de las 10 semanas
existentes. Sustituye a la auditoría de julio de 2026, que cubría 8 semanas.

Estado: ✅ resuelto · 🔄 se resuelve al adaptar cada semana (ver [índice](bootcamp/README.md)).

| Eje | Hallazgo | Estado |
|---|---|:--:|
| Extensión | 60 h (6 h/semana); tablas de tiempo que no sumaban el total declarado | 🔄 16 semanas de 10 h |
| Completitud | Sin bake, cache mounts, secretos de build, `develop.watch`, cosign, provenance, rootless, seccomp, devcontainers, Testcontainers ni proxy con TLS | 🔄 semanas 03, 09, 10, 12, 13 y 14 |
| Completitud | `4-recursos/` vacío en seis semanas | 🔄 |
| Completitud | Rúbricas con un quiz sin preguntas | 🔄 |
| Completitud | Enlaces a carpetas `solution/` inexistentes | ✅ |
| Pertinencia | Una sola semana para seguridad, escaneo, producción y CI/CD | 🔄 semanas 11 a 14 |
| Pertinencia | Ejemplos con MySQL y WordPress | 🔄 PostgreSQL |
| Seguridad | `trivy-action@master`, expuesta a compromisos de la cadena de suministro <!-- antipatron --> | ✅ fijada por SHA |
| Seguridad | Instaladores remotos ejecutados directamente en un shell | ✅ |
| Seguridad | Imágenes de terceros con etiqueta móvil | ✅ |
| Seguridad | `docker.sock` montado sin advertir que equivale a root | ✅ aviso en cada uso |
| Seguridad | Otras actions por tag y no por SHA | 🔄 semanas 11 a 13 |
| Seguridad | Puertos de bases de datos en todas las interfaces | 🔄 |
| Actualidad | Piso Docker 27, sin soporte desde mayo de 2025 | ✅ piso 29 |
| Actualidad | Node 22, PostgreSQL 16, Redis 7 | 🔄 versiones de [stack-versions](docs/stack-versions.md) |
| Actualidad | MailHog, abandonado desde 2020 | ✅ Mailpit |
| Actualidad | Enlaces externos muertos y Katacoda cerrado | ✅ |
| Gobernanza | README invitaba a abrir PR que un workflow cierra | ✅ |
| Gobernanza | Enlace a Discussions, desactivadas, y a un repositorio privado | ✅ |
| Gobernanza | Guía de autoría duplicada en dos archivos | ✅ `CLAUDE.md` |
| Gobernanza | Sin comprobaciones automáticas | ✅ `scripts/verificar.py` |
