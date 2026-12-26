<p align="center">
  <img src="assets/docker-bootcamp-banner.svg" alt="Docker Zero to Hero Bootcamp" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0-lightgrey.svg" alt="License CC BY-NC-SA 4.0"></a>
  <a href="#"><img src="https://img.shields.io/badge/weeks-10-yellow.svg" alt="10 Weeks"></a>
  <a href="#"><img src="https://img.shields.io/badge/hours-60-orange.svg" alt="60 Hours"></a>
  <a href="#"><img src="https://img.shields.io/badge/Docker-27+-2496ED?logo=docker&logoColor=white" alt="Docker 27+"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-Welcome-brightgreen?style=flat-square" alt="PRs Welcome"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇪🇸_Español-0969DA?style=for-the-badge&logoColor=white" alt="Spanish Version"></a>
</p>

---

## 📋 Description

**Docker Zero to Hero Bootcamp** is an intensive **10-week** training program designed to take you from container basics to deploying production-ready applications with Docker, including a Docker Swarm cluster.

This bootcamp is part of the **Zero to Hero** series and serves as ideal preparation for the next level: **Kubernetes**.

### 🎯 Objectives

Upon completing the bootcamp, students will be able to:

- ✅ Understand the difference between containers and virtual machines
- ✅ Create and optimize Docker images with Dockerfile
- ✅ Manage the complete container lifecycle
- ✅ Configure networks for inter-container communication
- ✅ Implement data persistence with volumes
- ✅ Orchestrate multi-container applications with Docker Compose
- ✅ Apply security best practices in containers
- ✅ Prepare applications for production environments
- ✅ Integrate Docker into basic CI/CD workflows

---

<!-- uso-ia:inicio -->
## 🤖 AI Use and Academic Integrity

> [!IMPORTANT]
> **You may use AI, but you must disclose and cite it.** Every submission includes a `USO-IA.md` file,
> even if you did not use AI. Submissions without it are not graded. Concealing AI use is treated as
> plagiarism.

- 📜 [AI use policy](docs/uso-de-ia.md) (in Spanish): what to disclose, how to cite it and how it affects grading.
- 📝 [`USO-IA.md` template](docs/plantillas/USO-IA.md) (in Spanish): copy it into every submission.

This material was developed with the assistance of generative AI. The commit history records the participation of Claude (Anthropic). The bootcamp author is responsible for its content.
<!-- uso-ia:fin -->

---

## 🗓️ Bootcamp Structure

|       Stage       | Weeks | Hours | Main Topics                                      |
| :---------------: | :---: | :---: | ------------------------------------------------ |
| **Fundamentals**  |  1-2  |  12h  | Basic concepts, installation, Dockerfile, images |
|  **Management**   |  3-4  |  12h  | Containers, lifecycle, networks, communication   |
|  **Persistence**  |   5   |  6h   | Volumes, bind mounts, backups                    |
| **Orchestration** |  6-7  |  12h  | Basic and advanced Docker Compose                |
|  **Production**   |   8   |  6h   | Security, best practices, CI/CD                  |
|    **Cluster**    | 9-10  |  12h  | Docker Swarm: nodes, services, stacks, operations |

**Total: 10 weeks** | **60 hours** of intensive training

---

## 📚 Weekly Content

Each week includes:

```
bootcamp/week-XX/
├── README.md                 # Description and objectives
├── rubrica-evaluacion.md     # Evaluation criteria
├── 0-assets/                 # Images and diagrams
├── 1-teoria/                 # Theoretical material
├── 2-ejercicios/             # Guided exercises
├── 3-proyecto/               # Weekly project
├── 4-recursos/               # Additional resources
│   ├── ebooks-free/
│   ├── videografia/
│   └── webgrafia/
└── 5-glosario/               # Key terms
```

### 🔑 Key Components

| Week | Topic                       | Description                                                    |
| ---- | --------------------------- | -------------------------------------------------------------- |
| [01](bootcamp/week-01-fundamentos_docker/README.md) | [**Docker Fundamentals**](bootcamp/week-01-fundamentos_docker/README.md) | Basic concepts, architecture, installation, essential commands |
| [02](bootcamp/week-02-imagenes_docker/README.md) | [**Docker Images**](bootcamp/week-02-imagenes_docker/README.md) | Dockerfile, layers, building, optimization, multi-stage builds |
| [03](bootcamp/week-03-gestion_contenedores/README.md) | [**Container Management**](bootcamp/week-03-gestion_contenedores/README.md) | Lifecycle, logs, exec, environment variables, resources        |
| [04](bootcamp/week-04-redes_docker/README.md) | [**Docker Networks**](bootcamp/week-04-redes_docker/README.md) | Bridge, host, overlay, internal DNS, port mapping              |
| [05](bootcamp/week-05-volumenes_persistencia/README.md) | [**Volumes and Persistence**](bootcamp/week-05-volumenes_persistencia/README.md) | Named volumes, bind mounts, tmpfs, backup and restore          |
| [06](bootcamp/week-06-docker_compose_basico/README.md) | [**Basic Docker Compose**](bootcamp/week-06-docker_compose_basico/README.md) | Multiple services, dependencies, override files                |
| [07](bootcamp/week-07-docker_compose_avanzado/README.md) | [**Advanced Docker Compose**](bootcamp/week-07-docker_compose_avanzado/README.md) | Profiles, extends, healthchecks, secrets, configs              |
| [08](bootcamp/week-08-seguridad_produccion/README.md) | [**Security and Production**](bootcamp/week-08-seguridad_produccion/README.md) | Non-root users, vulnerability scanning, basic CI/CD            |
| [09](bootcamp/week-09-docker_swarm/README.md) | [**Docker Swarm**](bootcamp/week-09-docker_swarm/README.md) | Cluster, managers and workers, services, overlay, routing mesh |
| [10](bootcamp/week-10-swarm_produccion/README.md) | [**Swarm in Production**](bootcamp/week-10-swarm_produccion/README.md) | Stacks, secrets, rolling updates, placement, cluster operations |

---

## 🛠️ Tech Stack

| Technology     | Version    | Use                 |
| -------------- | ---------- | ------------------- |
| Docker         | **27+**    | Container engine    |
| Docker Compose | **2.31+**  | Local orchestration |
| Git            | **2.40+**  | Version control     |
| VS Code        | **Latest** | Recommended editor  |

> Note: Docker Compose jumped from the `2.x` version series straight to `5.x` (skipping
> `3.x`/`4.x` to avoid confusion with the Compose file format version). `2.31+` remains a
> valid floor for everything in this bootcamp — don't worry if `docker compose version` shows
> a higher number.

**Development environment**: Docker Desktop (Windows/macOS) or Docker Engine (Linux)

---

## 🚀 Quick Start

### Prerequisites

- **Docker** and **Docker Compose** installed
- **Git** for version control
- **VS Code** (recommended) with included extensions
- Modern browser (Chrome, Firefox, Edge)

### 1. Clone the Repository

```bash
git clone https://github.com/ergrato-dev/bc-docker.git
cd bc-docker
```

### 2. Install VS Code Extensions

```bash
# Open in VS Code
code .

# Recommended extensions will appear automatically
# Or run: Ctrl+Shift+P → "Extensions: Show Recommended Extensions"
```

### 3. Verify Docker Installation

```bash
# Verify Docker
docker --version
docker compose version

# Run test container
docker run hello-world
```

### 4. Navigate to Current Week

```bash
cd bootcamp/week-01-fundamentos_docker
```

### 5. Follow Instructions

Each week contains a `README.md` with detailed instructions.

---

## 📊 Learning Methodology

### ⏱️ Weekly Time Distribution (6 hours)

| Activity     | Time | Description               |
| ------------ | ---- | ------------------------- |
| 📖 Theory    | 1.5h | Concepts and fundamentals |
| 💻 Exercises | 2.5h | Guided practice           |
| 🚀 Project   | 1.5h | Knowledge application     |
| 📚 Resources | 0.5h | Supplementary material    |

### 🏆 Evaluation System

| Evidence       | Weight | Description                              |
| -------------- | ------ | ---------------------------------------- |
| 🧠 Knowledge   | 30%    | Theoretical quiz (≥70% to pass)          |
| 💪 Performance | 40%    | Correctly completed exercises            |
| 📦 Product     | 30%    | Functional and documented weekly project |

---

## 🤝 Contributing

Contributions are welcome! This is an open-source educational project.

### How to Contribute

1. Read the [Contributing Guide](CONTRIBUTING.md)
2. Review the [Code of Conduct](CODE_OF_CONDUCT.md)
3. Fork the repository
4. Create your branch (`git checkout -b feature/new-feature`)
5. Commit with [Conventional Commits](https://www.conventionalcommits.org/) (`git commit -m 'feat: add new exercise'`)
6. Push to branch (`git push origin feature/new-feature`)
7. Open a Pull Request

### 📋 Contribution Areas

- ✨ Additional exercises
- 📚 Documentation improvements
- 🐛 Bug fixes
- 🎨 Visual resources (SVG diagrams)
- 🌐 Translations
- 📹 Tutorial videos

---

## 📞 Support

- 💬 **Discussions**: [GitHub Discussions](https://github.com/ergrato-dev/bc-docker/discussions)
- 🐛 **Issues**: [GitHub Issues](https://github.com/ergrato-dev/bc-docker/issues)

---

## 📄 License

This project is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0) - see the [LICENSE](LICENSE) file for details.

---

## 🏆 Acknowledgments

- [Docker](https://docker.com/) - For revolutionizing application deployment
- [Docker Hub](https://hub.docker.com/) - For the image registry
- [Play with Docker](https://labs.play-with-docker.com/) - For the online practice environment
- Docker Community - For resources and examples
- All contributors

---

## 📚 Additional Documentation

- [🤖 Copilot Instructions](.github/copilot-instructions.md)
- [🤝 Contributing Guide](CONTRIBUTING.md)
- [📜 Code of Conduct](CODE_OF_CONDUCT.md)
- [🔒 Security Policy](SECURITY.md)

---

## 🚀 What's Next?

After completing this bootcamp, you'll be ready for:

- 🎓 **Kubernetes Bootcamp** - Container orchestration at scale
- ☁️ Cloud deployment (AWS, GCP, Azure)
- 🔄 Advanced CI/CD pipelines

---

<p align="center">
  <strong>🐳 Docker Bootcamp - Zero to Hero</strong><br>
  <em>From zero to container expert in 10 weeks</em>
</p>

<p align="center">
  <a href="bootcamp/week-01-fundamentos_docker">Start Week 1</a> •
  <a href="docs">View Documentation</a> •
  <a href="https://github.com/ergrato-dev/bc-docker/issues">Report Issue</a> •
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

<p align="center">
  Made with ❤️ for the developer community
</p>
