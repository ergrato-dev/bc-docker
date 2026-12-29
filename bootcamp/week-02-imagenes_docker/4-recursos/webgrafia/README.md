# 🌐 Webgrafía — Semana 02

Enlaces comprobados el 2026-12-29.

## Documentación oficial de Docker

| Página | Por qué vale la pena |
|---|---|
| [Referencia del Dockerfile](https://docs.docker.com/reference/dockerfile/) | Cada instrucción con sus opciones. Se consulta, no se lee entera. Aquí está la tabla completa de `ENTRYPOINT` con `CMD` |
| [Buenas prácticas de build](https://docs.docker.com/build/building/best-practices/) | Las recomendaciones de Docker, instrucción por instrucción |
| [Contexto de build](https://docs.docker.com/build/concepts/context/) | La sintaxis exacta de `.dockerignore` y los contextos que no son una carpeta |
| [Caché de build](https://docs.docker.com/build/cache/) | Qué invalida cada tipo de paso. Prepara la semana 03 |
| [Multi-stage](https://docs.docker.com/build/building/multi-stage/) | `--target` y copiar desde imágenes externas, con ejemplos |
| [Variables de build](https://docs.docker.com/build/building/variables/) | `ARG` y `ENV`: alcance, valores por defecto y argumentos predefinidos |
| [Comprobaciones de build](https://docs.docker.com/reference/build-checks/) | Qué significa cada aviso de `docker build --check` |
| [Drivers de almacenamiento](https://docs.docker.com/engine/storage/drivers/) | Copy-on-write explicado con más detalle |

## Estándar OCI

| Página | Por qué vale la pena |
|---|---|
| [Especificación de imagen](https://github.com/opencontainers/image-spec/blob/main/spec.md) | La definición de índice, manifiesto, configuración y capa |
| [Anotaciones](https://github.com/opencontainers/image-spec/blob/main/annotations.md) | Los nombres `org.opencontainers.image.*` que puedes usar en `LABEL` |

## Gestores de paquetes en Docker

| Página | Por qué vale la pena |
|---|---|
| [uv en Docker](https://docs.astral.sh/uv/guides/integration/docker/) | La guía de los autores de uv: variables, multi-stage y desarrollo |
| [pnpm en Docker](https://pnpm.io/docker) | De aquí sale la forma de copiar pnpm desde su imagen |
| [Buenas prácticas de la imagen de Node](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md) | Usuario `node`, señales y memoria, por quienes mantienen la imagen |

## Imágenes base y herramientas

| Página | Por qué vale la pena |
|---|---|
| [distroless](https://github.com/GoogleContainerTools/distroless) | Qué contiene cada variante y para qué lenguajes hay |
| [scratch](https://hub.docker.com/_/scratch) | La imagen vacía, explicada por Docker |
| [node](https://hub.docker.com/_/node), [python](https://hub.docker.com/_/python) y [golang](https://hub.docker.com/_/golang) | Qué trae cada variante y cuándo recomiendan Alpine |
| [hadolint](https://github.com/hadolint/hadolint) | La lista de reglas, cada una con su explicación |
| [dive](https://github.com/wagoodman/dive) | Recorre las capas de una imagen en la terminal y enseña qué cambió cada una |
| [tini](https://github.com/krallin/tini) | Qué hace un proceso `init` dentro de un contenedor y por qué `--init` existe |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Videografía](../videografia/README.md) | [Glosario](../../5-glosario/README.md) |
