# Changelog

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [Unreleased]

### Added

- Malla de 16 semanas y 160 horas (10 h/semana) en 5 fases. Semanas nuevas: 03, 09, 10, 12, 13 y 14
- `CLAUDE.md` como guía de autoría única, índice `bootcamp/README.md` y documentación en `docs/`
- `scripts/verificar.py` y su workflow
- Semana 01 adaptada a Docker 29: 5 teorías, 5 prácticas ejecutadas y proyecto multiservicio con `up.sh` y `down.sh`
- Semana 02 reescrita: 6 teorías, 5 prácticas ejecutadas y proyecto de API en Node con pnpm, en dos etapas y sin root
- Semana 03 nueva: BuildKit, cache mounts, secretos, multiplataforma y bake; 6 teorías, 5 prácticas ejecutadas y proyecto de dos servicios

### Changed

- La caché de todas las semanas usa Valkey 9.2.2
- Renumeración: las antiguas semanas 03-07 pasan a 04-08, la 08 a 11, la 09 a 15 y la 10 a 16
- `2-ejercicios/` pasa a llamarse `2-practicas/`
- `README-EN.md` pasa a `README_EN.md`

### Removed

- Referencias a carpetas `solution/`
