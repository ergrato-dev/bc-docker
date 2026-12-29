# 🌐 Webgrafía — Semana 03

Enlaces comprobados el 2026-12-29.

## BuildKit y builders

| Página | Por qué vale la pena |
|---|---|
| [Builders](https://docs.docker.com/build/builders/) y [drivers](https://docs.docker.com/build/builders/drivers/) | Qué puede hacer cada driver, en una tabla |
| [Driver docker-container](https://docs.docker.com/build/builders/drivers/docker-container/) | Todas las opciones de `--driver-opt`, incluida la versión de BuildKit |
| [`buildx history`](https://docs.docker.com/reference/cli/docker/buildx/history/) | Consultar, exportar y borrar registros de builds |
| [Recolección de basura](https://docs.docker.com/build/cache/garbage-collection/) | Cuándo borra BuildKit la caché y cómo cambiar los límites |

## Caché

| Página | Por qué vale la pena |
|---|---|
| [Optimizar la caché](https://docs.docker.com/build/cache/optimize/) | Cache mounts por lenguaje, con la carpeta de cada gestor |
| [Backends de caché](https://docs.docker.com/build/cache/backends/) | Compara todos los tipos y explica `mode` |
| [Backend registry](https://docs.docker.com/build/cache/backends/registry/) | El más usado entre equipos |
| [uv en Docker](https://docs.astral.sh/uv/guides/integration/docker/) | De aquí sale `UV_LINK_MODE=copy`, con su motivo |

## Secretos

| Página | Por qué vale la pena |
|---|---|
| [Secretos de build](https://docs.docker.com/build/building/secrets/) | Archivo, variable, SSH y repositorios privados |
| [Procedencia](https://docs.docker.com/build/metadata/attestations/slsa-provenance/) | Qué incluye `mode=min` y qué `mode=max`. Prepara la semana 12 |

## Multiplataforma

| Página | Por qué vale la pena |
|---|---|
| [Builds multiplataforma](https://docs.docker.com/build/building/multi-platform/) | Las tres estrategias, con ejemplos |
| [Compilación cruzada con Dockerfile](https://www.docker.com/blog/faster-multi-platform-builds-dockerfile-cross-compilation-guide/) | El artículo que explica el patrón `BUILDPLATFORM` y `TARGETARCH` |
| [xx](https://github.com/tonistiigi/xx) | Ayudas para compilar C, Rust o cgo de forma cruzada, cuando Go puro no basta |
| [binfmt_misc](https://www.kernel.org/doc/html/latest/admin-guide/binfmt-misc.html) | Qué cambia en el kernel al activar la emulación |

## Bake

| Página | Por qué vale la pena |
|---|---|
| [Referencia del archivo](https://docs.docker.com/build/bake/reference/) | Cada campo de `target`, `group` y `variable`. Se consulta |
| [Matrix](https://docs.docker.com/build/bake/matrices/) | Varias listas y nombres calculados |
| [Contextos](https://docs.docker.com/build/bake/contexts/) | Un target como base de otro |

## Calidad

| Página | Por qué vale la pena |
|---|---|
| [Build checks](https://docs.docker.com/build/checks/) y [sus reglas](https://docs.docker.com/reference/build-checks/) | Directivas y una página por regla, con el ejemplo malo y el bueno |
| [hadolint](https://github.com/hadolint/hadolint) | La lista de reglas y el formato de `.hadolint.yaml` |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Videografía](../videografia/README.md) | [Glosario](../../5-glosario/README.md) |
