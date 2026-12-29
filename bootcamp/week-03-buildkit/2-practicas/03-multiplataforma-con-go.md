# Práctica 03 — Multiplataforma con Go

> La misma etiqueta para un servidor x86 y para una Raspberry Pi. Primero ves fallar el camino obvio, después compilas para las dos
> arquitecturas sin ejecutar ni una instrucción de arm64.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Reconocer un `exec format error` y explicar de dónde sale
- Compilar de forma cruzada con `BUILDPLATFORM`, `TARGETOS` y `TARGETARCH`
- Leer el índice de una imagen en tu equipo y en un registro
- Demostrar que un binario es de arm64 sin poder ejecutarlo

## 📋 Antes de empezar

- [Teoría 04](../1-teoria/04-multiplataforma.md) leída
- Sabes qué es un multi-stage: [práctica 04 de la semana 02](../../week-02-imagenes_docker/2-practicas/04-multi-stage-con-go.md)
- El puerto 5003 libre
- Las salidas son de un equipo **amd64 con Docker Engine, sin emulación**. En un Mac con chip de Apple, intercambia `amd64` y `arm64`.
  Docker Desktop trae emulación: allí el paso 2 no falla, solo va más lento

No instales nada para emular. En Linux eso registra intérpretes en el kernel de tu equipo, y esta práctica no lo necesita.

---

## Paso 1: El programa

**Por qué**: un binario que dice para qué arquitectura se compiló deja ver el resultado de cada paso.

**Comando**:

```bash
mkdir -p ~/s03/03-multi && cd ~/s03/03-multi
cat > main.go <<'EOF'
package main

import (
	"fmt"
	"runtime"
)

func main() {
	fmt.Printf("Hola desde %s/%s\n", runtime.GOOS, runtime.GOARCH)
}
EOF
printf 'module s03-hello\n\ngo 1.26\n' > go.mod
printf '*\n!go.mod\n!main.go\n' > .dockerignore
```

**Verifica**: qué plataformas puede ejecutar tu builder.

```bash
docker buildx inspect | grep Platforms
# Platforms:        linux/amd64, linux/amd64/v2, linux/amd64/v3, linux/amd64/v4
```

Si no aparece `linux/arm64`, no hay emulación.

---

## Paso 2: El camino obvio

**Por qué**: pides dos plataformas a un Dockerfile normal. BuildKit usa la imagen de Go **de cada destino**, y la de arm64 trae un
compilador de arm64.

**Comando**:

```bash
cat > Dockerfile.emulated <<'EOF'
FROM golang:1.26.12-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -o /hello .

FROM alpine:3.25.1
COPY --from=build /hello /usr/local/bin/hello
USER 10001:10001
CMD ["hello"]
EOF
docker build --progress=plain -f Dockerfile.emulated --platform linux/amd64,linux/arm64 -t s03-hello:emu . 2>&1 | grep 'exec'
# #18 0.188 exec /bin/sh: exec format error
# 0.188 exec /bin/sh: exec format error
```

**Verifica**: responde antes de seguir. El error es de `/bin/sh`, no de Go. ¿Por qué no llegó ni a arrancar el compilador?

---

## Paso 3: Compilación cruzada

**Por qué**: Go sabe generar binarios de otra arquitectura. Basta con que el compilador sea el de tu equipo y decirle el destino.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
# Esta etapa corre en la plataforma de quien construye
FROM --platform=$BUILDPLATFORM golang:1.26.12-alpine AS build
ARG TARGETOS TARGETARCH
WORKDIR /src
COPY go.mod main.go ./
RUN echo "compilo en $(uname -m) para $TARGETOS/$TARGETARCH" && \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags="-s -w" -o /hello .

# Esta es la de cada destino, y no ejecuta nada
FROM alpine:3.25.1
COPY --from=build /hello /usr/local/bin/hello
USER 10001:10001
CMD ["hello"]
EOF
docker build --progress=plain --platform linux/amd64,linux/arm64 -t s03-hello:1.0.0 . 2>&1 | grep -E '[0-9] compilo'
# #12 0.210 compilo en x86_64 para linux/arm64
# #13 0.203 compilo en x86_64 para linux/amd64
```

**Verifica**: dos compilaciones, las dos en x86_64. Una etiqueta con dos manifiestos:

```bash
docker image ls --tree s03-hello:1.0.0
# IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
# s03-hello:1.0.0      e308b1f042e3       20.2MB         9.48MB
# ├─ linux/amd64       0c492dfdbd16       15.3MB          4.6MB
# └─ linux/arm64       1315c04697bc       4.88MB         4.88MB
```

arm64 ocupa menos en disco porque solo está guardada: nadie la ha desempaquetado para ejecutarla.

---

## Paso 4: Ejecutar y no poder ejecutar

**Por qué**: Docker elige el manifiesto de tu plataforma. Pedir el otro a propósito enseña el error que verás el día que alguien publique
una sola arquitectura.

**Comando**:

```bash
docker run --rm s03-hello:1.0.0
# Hola desde linux/amd64
docker run --rm --platform linux/arm64 s03-hello:1.0.0
# exec /usr/local/bin/hello: exec format error
```

**Verifica**: la imagen de arm64 es correcta, aunque aquí no arranque. Saca el binario sin ejecutarlo y mira su cabecera:

```bash
docker create --platform linux/arm64 --name s03-arm s03-hello:1.0.0 > /dev/null
docker cp -q s03-arm:/usr/local/bin/hello ./hello-arm64
docker rm s03-arm
# s03-arm
od -An -tx1 -j18 -N2 hello-arm64
#  b7 00
```

Los bytes 18 y 19 de un ejecutable de Linux dicen la arquitectura: `b7 00` es arm64 y `3e 00`, amd64. Si tienes `file`, `file hello-arm64`
lo dice con palabras.

Esto prueba para qué se compiló. **No** prueba que el programa funcione en arm64: para eso hace falta ejecutarlo en una máquina arm64 o
emulada.

---

## Paso 5: El índice en un registro

**Por qué**: el índice es lo que descarga cualquier cliente. `imagetools` lo lee del registro sin bajar la imagen. El registro es de
la semana 10; aquí solo es un contenedor más.

**Comando**:

```bash
docker run -d --name s03-registry -p 127.0.0.1:5003:5000 registry:3.1.1
sleep 2
docker tag s03-hello:1.0.0 127.0.0.1:5003/s03-hello:1.0.0
docker push -q 127.0.0.1:5003/s03-hello:1.0.0
# 127.0.0.1:5003/s03-hello:1.0.0
docker buildx imagetools inspect 127.0.0.1:5003/s03-hello:1.0.0 | grep -E 'MediaType|Platform'
# MediaType: application/vnd.oci.image.index.v1+json
#   MediaType:   application/vnd.oci.image.manifest.v1+json
#   Platform:    linux/amd64
#   MediaType:   application/vnd.oci.image.manifest.v1+json
#   Platform:    linux/arm64
#   MediaType:   application/vnd.oci.image.manifest.v1+json
#   Platform:    unknown/unknown
#   MediaType:   application/vnd.oci.image.manifest.v1+json
#   Platform:    unknown/unknown
```

**Verifica**: hay cuatro manifiestos y pediste dos plataformas. Los `unknown/unknown` no son un error: son las procedencias, una por
plataforma.

```bash
docker buildx imagetools inspect 127.0.0.1:5003/s03-hello:1.0.0 | grep -c attestation-manifest
# 2
```

---

## ✅ Resultado

- [ ] Viste fallar un build por arquitectura y sabes por qué falla en `/bin/sh`
- [ ] Tu Dockerfile compila para dos plataformas en la tuya
- [ ] Sabes por qué la etapa final no lleva ningún `RUN`
- [ ] Demostraste que el binario es de arm64, y sabes qué no demuestra eso
- [ ] Sabes qué son los manifiestos `unknown/unknown`

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `Multi-platform build is not supported for the docker driver` | Tu motor usa el almacén de imágenes antiguo | [Teoría 04](../1-teoria/04-multiplataforma.md#el-almacén-de-imágenes): cómo comprobarlo y qué hacer |
| Las dos plataformas dicen `amd64` | Falta `ARG TARGETOS TARGETARCH` dentro de la etapa | Sin declararlos llegan vacíos y Go compila para tu equipo |
| `exec format error` con el Dockerfile bueno | Añadiste un `RUN` en la etapa final | Pásalo a la etapa de build |
| `port is already allocated` | Otro proceso usa el 5003 | Cambia el número en el `run` y en las etiquetas |

## 🧹 Limpieza

```bash
docker rm -f -v s03-registry
docker image rm s03-hello:1.0.0 127.0.0.1:5003/s03-hello:1.0.0
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 02 — Secreto de build](02-secreto-de-build.md) | [Práctica 04 — Bake con dos imágenes](04-bake-dos-imagenes.md) |
