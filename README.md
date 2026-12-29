<p align="center">
  <img src="assets/docker-bootcamp-banner.svg" alt="Bootcamp Docker Zero to Hero" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0-lightgrey.svg" alt="License CC BY-NC-SA 4.0"></a>
  <a href="#"><img src="https://img.shields.io/badge/semanas-16-yellow.svg" alt="16 Semanas"></a>
  <a href="#"><img src="https://img.shields.io/badge/horas-160-orange.svg" alt="160 Horas"></a>
  <a href="docs/stack-versions.md"><img src="https://img.shields.io/badge/Docker-29+-2496ED?logo=docker&logoColor=white" alt="Docker 29+"></a>
</p>

<p align="center">
  <a href="README_EN.md"><img src="https://img.shields.io/badge/🇺🇸_English-0969DA?style=for-the-badge&logoColor=white" alt="English Version"></a>
</p>

---

## 📋 Descripción

Bootcamp de **16 semanas a 10 h/semana (160 horas)** que lleva Docker **de cero a producción**: desde tu primer contenedor hasta un clúster Docker Swarm con despliegues sin corte, pasando por BuildKit, Compose, registros, seguridad, cadena de suministro y CI/CD.

### 🎯 Objetivos

Al finalizar el bootcamp serás capaz de:

- ✅ Explicar qué aísla un contenedor y qué comparte con el host
- ✅ Escribir Dockerfiles pequeños, reproducibles y sin root
- ✅ Usar BuildKit: caché, secretos de build, varias plataformas y bake
- ✅ Diseñar redes y persistencia, y restaurar un backup probado
- ✅ Definir aplicaciones completas con Docker Compose
- ✅ Desarrollar y probar dentro de contenedores
- ✅ Publicar imágenes en un registro e identificarlas por digest
- ✅ Endurecer un contenedor y demostrar qué contiene y quién lo construyó
- ✅ Automatizar build, pruebas, escaneo y publicación
- ✅ Operar una aplicación en un host y en un clúster Swarm

---

<!-- uso-ia:inicio -->
## 🤖 Uso de IA e integridad académica

> [!IMPORTANT]
> **Puedes usar IA, pero es obligatorio declararla y citarla.** Toda entrega incluye un archivo
> `USO-IA.md`, también si no usaste IA. Sin esa declaración, la entrega no se evalúa. Ocultar el uso de
> IA se trata como plagio.

- 📜 [Política de uso de IA](docs/uso-de-ia.md): qué se declara, cómo se cita y cómo afecta la evaluación.
- 📝 [Plantilla `USO-IA.md`](docs/plantillas/USO-IA.md): cópiala en cada entrega.

Este material se elaboró con asistencia de IA generativa. El autor del bootcamp responde por su contenido.
<!-- uso-ia:fin -->

---

## 📋 Prerrequisitos

| Qué se asume | Dónde se aprende si falta |
|---|---|
| Terminal: navegar, variables de entorno, ejecutar scripts | [bc-linux-commandline](https://github.com/ergrato-dev/bc-linux-commandline) |
| Git: commit, branch, push | [bc-github](https://github.com/ergrato-dev/bc-github) |

Equipo: Linux, macOS o Windows con WSL2, **8 GB de RAM** y 40 GB libres. La instalación se enseña en la Semana 01 y se resume en [`docs/setup-entorno.md`](docs/setup-entorno.md).

---

## 🗓️ Estructura del Bootcamp

<!-- fases:inicio -->
| Fase | Semanas | Horas | Temas |
|---|:--:|:--:|---|
| **1 · Fundamentos** | 01-04 | 40 h | Contenedores, Dockerfile, BuildKit, ciclo de vida |
| **2 · Aplicaciones multicontenedor** | 05-08 | 40 h | Redes, volúmenes, Compose básico y avanzado |
| **3 · Desarrollo y distribución** | 09-10 | 20 h | `watch`, devcontainers, Testcontainers, registros |
| **4 · Seguridad y entrega** | 11-13 | 30 h | Endurecimiento, SBOM, firma, CI/CD |
| **5 · Producción** | 14-16 | 30 h | Proxy con TLS, observabilidad, Swarm |
<!-- fases:fin -->

**Total: 16 semanas** | **160 horas**

<!-- semanas:inicio -->
| Semana | Tema | Estado |
|:--:|---|:--:|
| [01](bootcamp/week-01-fundamentos_docker/README.md) | [Fundamentos de Docker](bootcamp/week-01-fundamentos_docker/README.md) | ✅ |
| [02](bootcamp/week-02-imagenes_docker/README.md) | [Imágenes y Dockerfile](bootcamp/week-02-imagenes_docker/README.md) | ✅ |
| [03](bootcamp/week-03-buildkit/README.md) | [BuildKit: caché, secretos, multiplataforma y bake](bootcamp/week-03-buildkit/README.md) | ✅ |
| 04 | Gestión de contenedores | ⬜ |
| 05 | Redes en Docker | ⬜ |
| 06 | Volúmenes y persistencia | ⬜ |
| 07 | Docker Compose básico | ⬜ |
| 08 | Docker Compose avanzado | ⬜ |
| 09 | Desarrollo con contenedores | ⬜ |
| 10 | Registros y distribución de imágenes | ⬜ |
| 11 | Seguridad en ejecución | ⬜ |
| 12 | Cadena de suministro: escaneo, SBOM y firma | ⬜ |
| 13 | CI/CD con Docker | ⬜ |
| 14 | Producción en un host | ⬜ |
| 15 | Docker Swarm: clúster y servicios | ⬜ |
| 16 | Swarm en producción y proyecto final | ⬜ |
<!-- semanas:fin -->

✅ publicada con el formato y las 10 horas actuales · ⬜ en preparación.

---

## 📚 Contenido por Semana

```
bootcamp/week-NN-tema/
├── README.md                 # Objetivos, contenidos, tiempos, entregables
├── rubrica-evaluacion.md     # Criterios de evaluación
├── 0-assets/                 # Diagramas SVG
├── 1-teoria/                 # Material teórico
├── 2-practicas/              # Prácticas guiadas paso a paso
├── 3-proyecto/               # Proyecto semanal y su starter/
├── 4-recursos/               # ebooks-free, videografia, webgrafia
└── 5-glosario/               # Términos clave A-Z
```

---

## 🛠️ Stack Tecnológico

Versiones exactas y fecha de comprobación en [`docs/stack-versions.md`](docs/stack-versions.md).

| Tecnología | Uso |
|---|---|
| Docker Engine 29+ · Docker Compose 5+ · buildx | Motor, aplicaciones y builds |
| Python con uv · Node con pnpm · Go | Aplicaciones de ejemplo |
| PostgreSQL · Valkey · nginx | Servicios de las prácticas |
| Trivy · cosign · hadolint | Escaneo, firma y lint |
| Traefik · Docker Swarm | Producción |

---

## 🚀 Inicio Rápido

```bash
git clone https://github.com/ergrato-dev/bc-docker.git
cd bc-docker
docker version && docker compose version
docker run --rm hello-world
```

Después abre la [Semana 01](bootcamp/week-01-fundamentos_docker/README.md).

---

## 📊 Metodología

- 🧩 **Práctica deliberada**: cada paso con su porqué, su comando y su verificación
- 📌 **Versiones fijadas**: nada de `latest` en lo que ejecutas
- 🔐 **Seguridad por defecto**: puertos en `127.0.0.1`, sin root y sin secretos en la imagen

### Distribución del tiempo (10 h/semana)

| Actividad | Horas |
|---|:--:|
| 📖 Teoría | 2,5 |
| 💻 Prácticas | 4,5 |
| 🚀 Proyecto | 2,5 |
| 🧠 Quiz y recursos | 0,5 |

### Evaluación

| Evidencia | Peso | Instrumento |
|---|:--:|---|
| 🧠 Conocimiento | 30 % | Quiz semanal de 10 preguntas y sustentación |
| 💪 Desempeño | 40 % | Prácticas verificadas paso a paso |
| 📦 Producto | 30 % | Proyecto semanal |

**Criterio de aprobación**: mínimo 70 % en cada evidencia.

---

## 🤝 Contribuir

Las propuestas y los errores se reportan en los [issues](https://github.com/ergrato-dev/bc-docker/issues); el repositorio no acepta pull requests externos. Detalle en la [Guía de Contribución](CONTRIBUTING.md) y el [Código de Conducta](CODE_OF_CONDUCT.md). La guía de autoría es [`CLAUDE.md`](CLAUDE.md).

Vulnerabilidades: [Política de Seguridad](SECURITY.md).

## 📄 Licencia

CC BY-NC-SA 4.0 — ver [LICENSE](LICENSE).

---

<p align="center">
  <strong>🐳 Bootcamp Docker — Zero to Hero</strong><br>
  <em>16 semanas · 160 horas</em>
</p>

<p align="center">
  <a href="bootcamp/README.md">Ver Semanas</a> •
  <a href="docs/README.md">Ver Documentación</a> •
  <a href="https://github.com/ergrato-dev/bc-docker/issues">Reportar Issue</a>
</p>
