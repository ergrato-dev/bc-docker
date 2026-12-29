<p align="center">
  <img src="assets/docker-bootcamp-banner.svg" alt="Bootcamp Docker Zero to Hero" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0-lightgrey.svg" alt="License CC BY-NC-SA 4.0"></a>
  <a href="#"><img src="https://img.shields.io/badge/weeks-16-yellow.svg" alt="16 Weeks"></a>
  <a href="#"><img src="https://img.shields.io/badge/hours-160-orange.svg" alt="160 Hours"></a>
  <a href="docs/stack-versions.md"><img src="https://img.shields.io/badge/Docker-29+-2496ED?logo=docker&logoColor=white" alt="Docker 29+"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇪🇸_Español-0969DA?style=for-the-badge&logoColor=white" alt="Versión en español"></a>
</p>

---

## 📋 Description

A **16-week, 10 h/week (160 hours)** bootcamp that takes you from your first container to a Docker Swarm cluster with zero-downtime deployments, through BuildKit, Compose, registries, security, supply chain and CI/CD. The weekly content is written in Spanish.

---

<!-- uso-ia:inicio -->
## 🤖 AI Use and Academic Integrity

> [!IMPORTANT]
> **You may use AI, but you must disclose and cite it.** Every submission includes a `USO-IA.md` file,
> even if you did not use AI. Submissions without it are not graded. Concealing AI use is treated as
> plagiarism.

- 📜 [AI use policy](docs/uso-de-ia.md) (in Spanish): what to disclose, how to cite it and how it affects grading.
- 📝 [`USO-IA.md` template](docs/plantillas/USO-IA.md) (in Spanish): copy it into every submission.

This material was developed with the assistance of generative AI. The bootcamp author is responsible for its content.
<!-- uso-ia:fin -->

---

## 🗓️ Structure

<!-- fases:inicio -->
| Phase | Weeks | Hours | Topics |
|---|:--:|:--:|---|
| **1 · Foundations** | 01-04 | 40 h | Containers, Dockerfile, BuildKit, lifecycle |
| **2 · Multi-container applications** | 05-08 | 40 h | Networks, volumes, basic and advanced Compose |
| **3 · Development and distribution** | 09-10 | 20 h | `watch`, devcontainers, Testcontainers, registries |
| **4 · Security and delivery** | 11-13 | 30 h | Hardening, SBOM, signing, CI/CD |
| **5 · Production** | 14-16 | 30 h | TLS proxy, observability, Swarm |
<!-- fases:fin -->

**Total: 16 weeks** | **160 hours**

<!-- semanas:inicio -->
| Week | Topic | Status |
|:--:|---|:--:|
| [01](bootcamp/week-01-fundamentos_docker/README.md) | [Docker fundamentals](bootcamp/week-01-fundamentos_docker/README.md) | ✅ |
| [02](bootcamp/week-02-imagenes_docker/README.md) | [Images and Dockerfile](bootcamp/week-02-imagenes_docker/README.md) | ✅ |
| [03](bootcamp/week-03-buildkit/README.md) | [BuildKit: cache, secrets, multi-platform and bake](bootcamp/week-03-buildkit/README.md) | ✅ |
| 04 | Container management | ⬜ |
| 05 | Docker networking | ⬜ |
| 06 | Volumes and persistence | ⬜ |
| 07 | Docker Compose basics | ⬜ |
| 08 | Advanced Docker Compose | ⬜ |
| 09 | Developing with containers | ⬜ |
| 10 | Registries and image distribution | ⬜ |
| 11 | Runtime security | ⬜ |
| 12 | Supply chain: scanning, SBOM and signing | ⬜ |
| 13 | CI/CD with Docker | ⬜ |
| 14 | Production on a single host | ⬜ |
| 15 | Docker Swarm: cluster and services | ⬜ |
| 16 | Swarm in production and final project | ⬜ |
<!-- semanas:fin -->

✅ published with the current format and 10 hours · ⬜ in progress.

## ⏱️ Weekly time (10 hours)

Theory 2.5 h · guided practice 4.5 h · project 2.5 h · quiz and resources 0.5 h.

## 📊 Assessment

Knowledge 30 % (weekly 10-question quiz and oral defense), performance 40 % (guided practices), product 30 % (weekly project). Minimum 70 % in each one.

## 🚀 Quick start

```bash
git clone https://github.com/ergrato-dev/bc-docker.git
cd bc-docker
docker version && docker compose version
docker run --rm hello-world
```

Pinned versions: [`docs/stack-versions.md`](docs/stack-versions.md).

## 🤝 Contributing

Report errors and ideas in the [issues](https://github.com/ergrato-dev/bc-docker/issues). External pull requests are closed automatically.

## 📄 License

CC BY-NC-SA 4.0 — see [LICENSE](LICENSE).
