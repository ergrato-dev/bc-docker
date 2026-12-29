# Preparar el entorno

Resumen para quien ya sabe instalar software en su sistema. La explicación completa está en la
[Semana 01](../bootcamp/week-01-fundamentos_docker/1-teoria/04-instalacion.md).

| Necesitas | Mínimo |
|---|---|
| Sistema | Linux, macOS, o Windows 11 con WSL2 |
| RAM y disco | 8 GB y 40 GB libres |
| Docker Engine | 29 |
| Docker Compose | 5 |
| Git | 2.40 |

## Instalar

| Sistema | Guía oficial |
|---|---|
| Ubuntu | [Docker Engine en Ubuntu](https://docs.docker.com/engine/install/ubuntu/) |
| Debian | [Docker Engine en Debian](https://docs.docker.com/engine/install/debian/) |
| Fedora | [Docker Engine en Fedora](https://docs.docker.com/engine/install/fedora/) |
| Windows | [Docker Desktop con WSL2](https://docs.docker.com/desktop/setup/install/windows-install/) |
| macOS | [Docker Desktop en Mac](https://docs.docker.com/desktop/setup/install/mac-install/) |

> ⚠️ En Linux, pertenecer al grupo `docker` equivale a ser root en tu equipo. Agrega solo tu usuario, y
> solo en tu máquina de trabajo.

## Comprobar

```bash
docker version --format '{{.Server.Version}}'   # 29 o superior
docker compose version --short                  # 5 o superior
docker buildx version
docker run --rm hello-world
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Documentación](README.md) | [Versiones del stack](stack-versions.md) |
