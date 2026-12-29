# Práctica 04 — Bake con dos imágenes

> Dos imágenes, dos plataformas, etiquetas y argumentos: cuatro líneas de comando que nadie recuerda igual. Las pasas a un archivo
> que se revisa en Git.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Construir dos imágenes con un comando y en paralelo
- Ver qué va a hacer bake antes de que lo haga
- Quitar la repetición con variables, herencia y `matrix`
- Rechazar una versión mal escrita antes de construir

## 📋 Antes de empezar

- [Teoría 05](../1-teoria/05-bake.md) leída
- [Práctica 03](03-multiplataforma-con-go.md) hecha: el Dockerfile parte del mismo patrón
- `jq` instalado

---

## Paso 1: Dos programas, un Dockerfile

**Por qué**: los dos se compilan igual. Lo único que cambia es la carpeta, así que va en un `ARG`.

**Comando**:

```bash
mkdir -p ~/s03/04-bake/cmd/greeter ~/s03/04-bake/cmd/clock && cd ~/s03/04-bake
printf 'module s03-bake\n\ngo 1.26\n' > go.mod
cat > cmd/greeter/main.go <<'EOF'
package main

import "fmt"

var version = "dev"

func main() {
	fmt.Println("greeter", version, "- hola")
}
EOF
cat > cmd/clock/main.go <<'EOF'
package main

import (
	"fmt"
	"time"
)

var version = "dev"

func main() {
	fmt.Println("clock", version, "-", time.Now().UTC().Format(time.RFC3339))
}
EOF
printf '*\n!go.mod\n!cmd/\n' > .dockerignore
cat > Dockerfile <<'EOF'
FROM --platform=$BUILDPLATFORM golang:1.26.12-alpine AS build
WORKDIR /src
COPY go.mod ./
COPY cmd/ ./cmd/
ARG TARGETOS TARGETARCH CMD_NAME
ARG APP_VERSION=dev
RUN --mount=type=cache,id=s03-go-build,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH \
    go build -trimpath -ldflags="-s -w -X main.version=$APP_VERSION" -o /app "./cmd/$CMD_NAME"

FROM alpine:3.25.1
COPY --from=build /app /usr/local/bin/app
USER 10001:10001
CMD ["app"]
EOF
```

**Verifica**:

```bash
docker build --check . 2>&1 | tail -1
# Check complete, no warnings found.
```

---

## Paso 2: Un target por imagen

**Por qué**: un `target` es un `docker build` escrito. Un `group` es una lista de targets, y `default` es el que se construye si no
dices nada.

**Comando**:

```bash
cat > docker-bake.hcl <<'EOF'
group "default" {
  targets = ["greeter", "clock"]
}

target "greeter" {
  context = "."
  args    = { CMD_NAME = "greeter", APP_VERSION = "1.0.0" }
  tags    = ["s03-greeter:1.0.0"]
}

target "clock" {
  context = "."
  args    = { CMD_NAME = "clock", APP_VERSION = "1.0.0" }
  tags    = ["s03-clock:1.0.0"]
}
EOF
docker buildx bake --progress=plain > bake.log 2>&1; echo "código $?"
# código 0
docker run --rm s03-greeter:1.0.0
# greeter 1.0.0 - hola
docker run --rm s03-clock:1.0.0
# clock 1.0.0 - 2026-12-29T06:46:31Z
```

**Verifica**: el paso común aparece una vez y la compilación, dos.

```bash
grep -E 'COPY cmd/|go build' bake.log | cut -c1-60 | sort -u
# #11 [greeter build 4/5] COPY cmd/ ./cmd/
# #12 [greeter build 5/5] RUN --mount=type=cache,id=s03-go-bui
# #13 [clock build 5/5] RUN --mount=type=cache,id=s03-go-build
```

BuildKit unió los dos builds en un solo grafo. `COPY cmd/` es idéntico en los dos, así que lo hizo una vez.

---

## Paso 3: Variables, herencia y matrix

**Por qué**: la versión está escrita cuatro veces. El día que cambie, alguien olvidará una.

**Comando**:

```bash
cat > docker-bake.hcl <<'EOF'
variable "VERSION" {
  default = "1.0.0"
}

group "default" {
  targets = ["app"]
}

# Lo común a todas las imágenes
target "_common" {
  context   = "."
  platforms = ["linux/amd64", "linux/arm64"]
}

target "app" {
  name     = cmd
  inherits = ["_common"]
  matrix = {
    cmd = ["greeter", "clock"]
  }
  args = {
    CMD_NAME    = cmd
    APP_VERSION = VERSION
  }
  tags = ["s03-${cmd}:${VERSION}"]
}
EOF
docker buildx bake --print 2> /dev/null | jq -c '.target[] | {tags, platforms, args}'
# {"tags":["s03-clock:1.0.0"],"platforms":["linux/amd64","linux/arm64"],"args":{"APP_VERSION":"1.0.0","CMD_NAME":"clock"}}
# {"tags":["s03-greeter:1.0.0"],"platforms":["linux/amd64","linux/arm64"],"args":{"APP_VERSION":"1.0.0","CMD_NAME":"greeter"}}
```

`--print` no construye: enseña lo que se pediría, con las variables ya resueltas. `matrix` generó un target por cada valor de `cmd`.

**Verifica**: constrúyelo. Son cuatro compilaciones, y una tercera imagen solo te costaría una palabra en la lista.

```bash
docker buildx bake --progress=plain 2>&1 | grep -oE '^#[0-9]+ \[[a-z]+ linux[^ ]* build 5/5\]' | sort -u
# #11 [greeter linux/amd64 build 5/5]
# #14 [clock linux/amd64 build 5/5]
# #18 [clock linux/amd64->arm64 build 5/5]
# #19 [greeter linux/amd64->arm64 build 5/5]
```

---

## Paso 4: Cambiar sin editar

**Por qué**: la versión la decide quien publica. Una variable de entorno con el mismo nombre gana al valor por defecto, y `--set`
cambia cualquier campo.

**Comando**:

```bash
VERSION=1.1.0 docker buildx bake --progress=quiet greeter
docker run --rm s03-greeter:1.1.0
# greeter 1.1.0 - hola
docker buildx bake --set '*.platform=linux/amd64' --print 2> /dev/null | jq -c '.target[].platforms'
# ["linux/amd64"]
# ["linux/amd64"]
```

**Verifica**: `greeter` es un target aunque no esté escrito con ese nombre.

```bash
docker buildx bake --list=targets 2> /dev/null
# TARGET	DESCRIPTION
# app	clock, greeter
# clock
# default	app
# greeter
```

---

## Paso 5: Rechazar una versión mala

**Por qué**: `VERSION=v1` construiría sin quejarse y dejaría etiquetas que rompen el orden. Mejor que falle al leer el archivo.

**Comando**: añade el bloque `validation` a la variable.

```bash
cat > version.hcl <<'EOF'
variable "VERSION" {
  default = "1.0.0"
  validation {
    condition     = can(regex("^[0-9]+[.][0-9]+[.][0-9]+$", VERSION))
    error_message = "VERSION debe tener la forma 1.2.3."
  }
}
EOF
{ cat version.hcl; sed '1,3d' docker-bake.hcl; } > new.hcl && mv new.hcl docker-bake.hcl && rm version.hcl
VERSION=v1 docker buildx bake --print 2>&1 | tail -1
# ERROR: docker-bake.hcl:4,21-70: Validation failed; VERSION debe tener la forma 1.2.3.
```

**Verifica**: con una versión correcta sigue funcionando.

```bash
VERSION=1.2.0 docker buildx bake --print 2> /dev/null | jq -r '.target[].tags[]'
# s03-clock:1.2.0
# s03-greeter:1.2.0
```

---

## ✅ Resultado

- [ ] Construiste dos imágenes con un comando y sabes qué paso compartieron
- [ ] Usas `--print` antes de construir algo que no conoces
- [ ] La versión está escrita en un solo sitio
- [ ] Sabes qué genera `matrix` y para qué sirve `name`
- [ ] Una versión mal escrita no llega a construirse

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `couldn't find a bake definition` | No hay `docker-bake.hcl` en esta carpeta | Entra en la carpeta, o indica el archivo con `-f` |
| `failed to find target` | El nombre no existe | `docker buildx bake --list=targets` |
| Cambias `VERSION` y no pasa nada | La variable de entorno no se llama igual, o no la exportaste | Escríbela delante del comando |
| `no Go files in /src/cmd` | `CMD_NAME` llegó vacío | Construiste con `docker build`, no con bake |

## 🧹 Limpieza

```bash
docker image rm s03-greeter:1.0.0 s03-greeter:1.1.0 s03-clock:1.0.0
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 03 — Multiplataforma con Go](03-multiplataforma-con-go.md) | [Práctica 05 — hadolint y build checks](05-hadolint-y-build-checks.md) |
