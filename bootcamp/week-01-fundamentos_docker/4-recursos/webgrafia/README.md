# 🌐 Webgrafía — Semana 01

Enlaces comprobados el 2026-12-29.

## Documentación oficial de Docker

| Página | Por qué vale la pena |
|---|---|
| [Instalar Docker Engine en Ubuntu](https://docs.docker.com/engine/install/ubuntu/) | La fuente de los pasos de la teoría 04; mírala aquí si algo cambia |
| [Pasos posteriores en Linux](https://docs.docker.com/engine/install/linux-postinstall/) | El grupo `docker` y su advertencia, con las palabras de Docker |
| [Superficie de ataque del daemon](https://docs.docker.com/engine/security/#docker-daemon-attack-surface) | Por qué quien controla el daemon controla el equipo |
| [Docker Desktop con WSL2](https://docs.docker.com/desktop/features/wsl/) | Cómo integrar tu distribución si elegiste Docker Desktop |
| [Referencia de docker run](https://docs.docker.com/reference/cli/docker/container/run/) | Todas las opciones, con ejemplos. Se consulta, no se lee entera |
| [Límites de recursos](https://docs.docker.com/engine/containers/resource_constraints/) | Qué hacen exactamente `--memory`, `--memory-swap` y `--cpus` |
| [Publicar puertos](https://docs.docker.com/engine/network/port-publishing/) | Qué ocurre cuando no escribes `127.0.0.1` |
| [Almacén de imágenes de containerd](https://docs.docker.com/engine/storage/containerd/) | Qué cambió en Docker 29 y por qué las imágenes ocupan más |
| [Dar formato a la salida](https://docs.docker.com/engine/cli/formatting/) | Para escribir tus propios `--format` |

## Kernel y estándares

| Página | Por qué vale la pena |
|---|---|
| [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) | La lista completa de namespaces y qué separa cada uno |
| [Cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) | El significado exacto de `memory.max` y `memory.events` |
| [Open Container Initiative](https://opencontainers.org/) | Quién mantiene los estándares y con qué objetivo |
| [runc](https://github.com/opencontainers/runc) | La pieza que crea el contenedor; su README enseña a usarla sin Docker |
| [What even is a container?](https://jvns.ca/blog/2016/10/10/what-even-is-a-container/) | Julia Evans lo explica en pocos párrafos y con dibujos |

## Las imágenes de la semana

| Página | Por qué vale la pena |
|---|---|
| [nginx](https://hub.docker.com/_/nginx) | Dónde van los archivos de la web y cómo se configura |
| [postgres](https://hub.docker.com/_/postgres) | Qué variables acepta y dónde guarda los datos desde la versión 18 |
| [valkey](https://hub.docker.com/r/valkey/valkey) | Las etiquetas disponibles y las opciones de arranque |
| [adminer](https://hub.docker.com/_/adminer) | Cómo indicarle el servidor por defecto |

## Para practicar sin instalar

| Página | Por qué vale la pena |
|---|---|
| [Play with Docker](https://labs.play-with-docker.com/) | Un Docker temporal en el navegador si tu instalación falla el primer día. Pide una cuenta de Docker |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Videografía](../videografia/README.md) | [Glosario](../../5-glosario/README.md) |
