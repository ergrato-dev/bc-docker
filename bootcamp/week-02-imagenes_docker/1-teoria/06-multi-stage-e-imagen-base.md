# Multi-stage e imagen base

> Para compilar un programa hacen falta herramientas que no hacen falta para ejecutarlo. Construir en una etapa y publicar otra
> deja fuera el compilador, el gestor de paquetes y los fallos de seguridad que vienen con ellos.

![La etapa de build tiene compilador y código; solo el binario pasa a la etapa final, que es la que se publica](../0-assets/05-multi-stage.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Escribir un Dockerfile con dos etapas y explicar qué parte se publica
- Decidir qué se copia de una etapa a otra
- Traer pnpm o uv con versión fijada desde su imagen oficial
- Comparar slim, Alpine, distroless y scratch por lo que traen y por lo que falta
- Elegir una imagen base con argumentos, no por ser la más pequeña

## 1. Qué problema resuelve

Un programa en Go de cincuenta líneas necesita el compilador para construirse. La imagen resultante ocupa 490 MB, y el binario, 8.
El resto es peso que se descarga en cada servidor, y también **superficie de ataque**: un shell, un gestor de paquetes y un
compilador a disposición de quien consiga entrar.

Borrar el compilador al final no sirve, porque sigue en su capa. La solución es empezar otra imagen.

## 2. Cómo funciona

### Varias etapas en un Dockerfile

Cada `FROM` abre una **etapa** nueva y vacía de lo anterior. Se publica la última; de las demás solo pasa lo que copies con
`COPY --from`:

```dockerfile
FROM golang:1.26.12-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /check .

FROM alpine:3.25.1
COPY --from=build /check /check
USER 65532:65532
ENTRYPOINT ["/check"]
```

La imagen final tiene Alpine y un archivo. Ni el código fuente ni Go están en ella, tampoco en una capa escondida.

- Ponle nombre a cada etapa con `AS`. `--from=0` funciona, pero se rompe si alguien añade otra.
- BuildKit construye **solo las etapas de las que depende la que pides**. Con `--target build` te detienes en una, útil para
  probar o depurar.
- La configuración no pasa. `ENV`, `USER` y `WORKDIR` de la primera etapa no existen en la segunda.

### Copiar desde otra imagen

`--from` también acepta una imagen publicada. Es la forma de traer una herramienta con versión exacta, sin instalador:

```dockerfile
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
```

Para **pnpm** es igual, con su imagen oficial:

```dockerfile
FROM node:24.24.0-alpine AS deps
COPY --from=ghcr.io/pnpm/pnpm:12.30.1-alpine /opt/pnpm /opt/pnpm
RUN ln -s /opt/pnpm/pnpm /usr/local/bin/pnpm
```

La variante tiene que coincidir con tu base: `-alpine` para Alpine, y sin sufijo para Debian y Ubuntu.

> 💡 Muchos tutoriales usan `corepack enable`. Corepack venía incluido en Node, pero **desde Node 25 ya no**. En Node 24 aún está,
> así que ese Dockerfile funciona hoy y fallará al subir de versión. Copiar desde la imagen oficial vale para las dos.

### Qué se copia en cada lenguaje

| Lenguaje | La etapa de build deja | La final necesita |
|---|---|---|
| Go, Rust | Un binario | Solo el binario |
| Node | `node_modules` de producción, o el código compilado | Node y esos archivos |
| Python | Un entorno virtual `.venv` | Python, en la **misma ruta y versión**, y el `.venv` |

En Node y Python no puedes prescindir del intérprete, así que el ahorro es menor. Aun así salen el gestor de paquetes, su caché y
las dependencias de desarrollo.

### Las familias de imagen base

Medido con `docker image ls`:

| Imagen | DISK USAGE | CONTENT SIZE | Shell | Gestor de paquetes |
|---|--:|--:|:--:|:--:|
| `node:24.24.0` | 1,65 GB | 427 MB | Sí | apt |
| `node:24.24.0-slim` | 333 MB | 83,9 MB | Sí | apt |
| `node:24.24.0-alpine` | 244 MB | 63,2 MB | Sí | apk |
| distroless `nodejs24-debian13` | 215 MB | 55,7 MB | No | No |

| Familia | Qué es | Cuándo encaja |
|---|---|---|
| **Completa** | Debian con compiladores y bibliotecas | Etapa de build que compila extensiones |
| **slim** | Debian con lo mínimo | Opción por defecto en Python |
| **Alpine** | Distribución mínima con `musl` en lugar de `glibc` | Node y herramientas pequeñas |
| **distroless** | Solo lo que necesita el programa: certificados, zonas horarias, usuarios | Producción, si no necesitas shell |
| **scratch** | Nada, literalmente | Binarios que no dependen de ningún archivo |

### musl y glibc

La biblioteca de C es la pieza que casi todo programa usa para hablar con el sistema. Debian usa **glibc**; Alpine, **musl**. Un
binario enlazado contra una no funciona con la otra.

En Python se nota: muchos paquetes traen código compilado, y se publica un archivo distinto para cada biblioteca. Si un paquete no
ofrece el de musl, hay que compilarlo en tu build, con más herramientas y más tiempo. Por eso con Python se empieza por `slim`.

### Lo que falta en scratch

El mismo comprobador de URL de la [práctica 04](../2-practicas/04-multi-stage-con-go.md), sobre tres bases:

| Base | DISK USAGE | Resultado con `https://` |
|---|--:|---|
| `alpine:3.25.1` | 21,4 MB | `200 OK` |
| distroless static | 15 MB | `200 OK` |
| `scratch` | 8,39 MB | `x509: certificate signed by unknown authority` |

En `scratch` no hay lista de autoridades de certificación, así que ningún certificado es de confianza. Tampoco hay zonas horarias,
usuarios ni `/tmp`. Y si el binario está enlazado de forma dinámica, falla con un mensaje que confunde:

```
exec /ls: no such file or directory
```

El archivo existe. Lo que no existe es el cargador que ese binario necesita. `CGO_ENABLED=0` evita el problema en Go.

### Fijar una imagen sin versiones

distroless no publica etiquetas con versión: `nonroot` se mueve. Para fijarla se usa el digest, y se conserva la etiqueta como
información para quien lee:

```dockerfile
FROM gcr.io/distroless/static-debian13:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5
```

Si hay digest, Docker ignora la etiqueta. A cambio, no recibes parches hasta que lo cambies tú.

## 3. Cómo se usa

### Elegir la base

1. ¿Tu programa es un binario estático? distroless static. `scratch` solo si sabes que no necesita certificados ni zonas horarias.
2. ¿Es Python? `slim`.
3. ¿Es Node? `alpine`, o `slim` si una dependencia nativa da problemas.
4. ¿Necesitas compilar algo? La imagen completa, pero en la etapa de build.

El tamaño no es el único criterio. Una base sin shell es más segura y también más difícil de diagnosticar a las tres de la mañana.
Elige la más pequeña **que tu equipo sepa operar**.

### Construir una etapa concreta

```bash
docker build --target alpine -t s02-check:alpine .
docker build --target distroless -t s02-check:distroless .
```

### Diagnosticar sin shell

`docker exec … sh` no funciona donde no hay `sh`:

```
exec: "sh": executable file not found in $PATH
```

Siguen sirviendo `docker logs`, `docker inspect`, `docker top` y `docker cp`, que no ejecutan nada dentro. Para entrar en su red o ver
sus procesos, arranca otro contenedor con herramientas que comparta sus namespaces:

```bash
docker run --rm -it --network container:s02-api --pid container:s02-api alpine:3.25.1 sh
```

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Publicar la imagen con el compilador | Pesa cientos de megas y trae herramientas para un atacante | Dos etapas |
| `COPY --from=build / /` | Te llevas todo lo que querías dejar | Copiar solo el resultado |
| Alpine con Python «porque pesa menos» | Si falta un paquete para musl, compilas en cada build | `slim` |
| `scratch` por tener la imagen más pequeña | Fallan HTTPS, zonas horarias y el diagnóstico | distroless static |
| ❌ `corepack prepare pnpm@latest` | Versión distinta cada día, y corepack no está desde Node 25 | `COPY --from=ghcr.io/pnpm/pnpm:12.30.1-alpine` |
| Instalar las dependencias de desarrollo en la etapa final | Más peso y más vulnerabilidades sin uso | `--prod` en pnpm, `--no-dev` en uv |

## ✅ Checklist de Verificación

- [ ] Sé qué etapa se publica y cómo pasa un archivo de una a otra
- [ ] Sé por qué lo que se queda en la etapa de build no está en ninguna capa de la imagen final
- [ ] Sé traer pnpm o uv con versión exacta sin instalador
- [ ] Sé qué diferencia a Alpine de Debian y por qué importa en Python
- [ ] Sé decir dos cosas que faltan en `scratch`
- [ ] Sé cómo fijar una imagen que no tiene etiquetas con versión
- [ ] Sé diagnosticar un contenedor sin shell

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Orden de capas y caché](05-capas-y-cache.md) | [Práctica 01 — Primera imagen](../2-practicas/01-primera-imagen.md) |
