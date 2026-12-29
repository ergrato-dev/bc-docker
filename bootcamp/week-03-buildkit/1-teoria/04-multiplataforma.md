# Multiplataforma

> Una imagen lleva programas compilados, y un programa compilado sirve para una arquitectura. Publicar para varias con la misma etiqueta
> es fácil; hacerlo sin que el build tarde diez veces más depende de quién ejecuta el compilador.

![Emular ejecuta el compilador del destino; la compilación cruzada ejecuta el tuyo y solo cambia el binario](../0-assets/04-compilacion-cruzada.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Explicar qué significa `exec format error` y dónde se origina
- Elegir entre emulación, compilación cruzada y máquinas nativas
- Usar `BUILDPLATFORM`, `TARGETOS` y `TARGETARCH` en el sitio correcto
- Leer un índice y saber qué son sus entradas `unknown/unknown`
- Decir qué has probado, y qué no, cuando construyes para una arquitectura que no tienes

## 1. Qué problema resuelve

Construyes en tu portátil, funciona, lo despliegas y el servidor responde:

```
exec /usr/local/bin/hello: exec format error
```

El archivo existe y tiene permisos. El kernel lo abrió, miró su cabecera y es de otra arquitectura. Pasa cada vez más, porque conviven
dos: **amd64** (Intel y AMD) y **arm64** (Mac con chip de Apple, Raspberry Pi y los servidores más baratos de casi todas las nubes).

En la [semana 01](../../week-01-fundamentos_docker/2-practicas/02-explorar-imagenes.md) viste que `alpine:3.25.1` funciona en todas:
su etiqueta apunta a un índice con un manifiesto por plataforma. Aquí construyes uno.

## 2. Cómo funciona

### Pedir varias plataformas

```bash
docker build --platform linux/amd64,linux/arm64 -t app:1 .
```

BuildKit recorre el Dockerfile una vez por plataforma y junta los resultados en un índice. La pregunta es qué pasa en los `RUN` de
arm64 cuando tu CPU es amd64.

### Tres estrategias

| Estrategia | Quién ejecuta los `RUN` | Coste |
|---|---|---|
| **Emulación** | QEMU, traduciendo instrucciones | No tocas el Dockerfile. Compilar es varias veces más lento |
| **Compilación cruzada** | Tu CPU, generando código para otra | Cambias el Dockerfile y el lenguaje debe permitirlo |
| **Nodos nativos** | Una máquina de cada arquitectura | Rápido y real. Hay que tener las máquinas |

La emulación necesita que el kernel sepa a quién llamar cuando encuentra un ejecutable de arm64. Docker Desktop lo trae configurado. En
un Linux con Docker Engine no está, y activarlo registra intérpretes en el **kernel del host**, para todo el equipo y no solo para
Docker. Es una decisión de quien administra la máquina, no un paso de un README.

Sin emulación, el primer `RUN` de arm64 falla:

```
#18 [linux/arm64 build 4/4] RUN CGO_ENABLED=0 go build -o /hello .
#18 0.188 exec /bin/sh: exec format error
```

Falla `/bin/sh`, antes de llegar a Go. Los `COPY` y `WORKDIR` anteriores funcionaron, porque los hace BuildKit sin ejecutar nada de la
imagen. De ahí sale la regla de esta semana: **una etapa sin `RUN` se construye para cualquier plataforma en cualquier máquina**.

### Las variables

BuildKit define estos argumentos en cada build:

| Variable | Valor en un PC que construye para arm64 |
|---|---|
| `BUILDPLATFORM` | `linux/amd64`: la máquina que construye |
| `TARGETPLATFORM` | `linux/arm64`: el destino |
| `TARGETOS`, `TARGETARCH` | `linux` y `arm64` |

En un `FROM --platform=` se usan directamente. Dentro de una etapa hay que declararlas con `ARG`; si no, llegan **vacías**. Con Go eso
no da error: compila para tu equipo, y la imagen de arm64 sale con un binario de amd64.

### Compilación cruzada con Go

```dockerfile
FROM --platform=$BUILDPLATFORM golang:1.26.12-alpine AS build
ARG TARGETOS TARGETARCH
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -o /hello .

FROM alpine:3.25.1
COPY --from=build /hello /usr/local/bin/hello
USER 10001:10001
CMD ["hello"]
```

1. `--platform=$BUILDPLATFORM` fija la primera etapa a tu máquina: el compilador es el tuyo.
2. `GOARCH` le dice para quién compilar.
3. La segunda etapa no lleva `--platform`, así que es la del destino. Solo tiene un `COPY`, y no hay nada que emular.

En la salida, los pasos cruzados llevan una flecha: `[linux/amd64->arm64 build 4/4]`.

`CGO_ENABLED=0` importa más que antes: con cgo haría falta también un compilador de C para arm64.

### Y con Python

Python no se compila, pero sus paquetes sí: `pydantic-core` o `numpy` llevan bibliotecas nativas. uv sabe descargar los de otra
plataforma:

```dockerfile
FROM --platform=$BUILDPLATFORM ghcr.io/astral-sh/uv:0.14.0 AS uv
FROM --platform=$BUILDPLATFORM python:3.14.11-slim-trixie AS build
COPY --from=uv /uv /usr/local/bin/uv
RUN uv sync --locked --no-dev --python-platform aarch64-unknown-linux-gnu
```

El entorno resultante contiene bibliotecas de arm64 instaladas por un uv de amd64. Funciona mientras todos tus paquetes publiquen un
binario para esa plataforma. Si alguno hay que compilarlo, este camino no sirve.

Fíjate en la primera línea. `COPY --from=ghcr.io/astral-sh/uv:0.14.0`, como en la semana 02, trae el uv **del destino**, y al
ejecutarlo da `uv: Exec format error`. Una imagen usada en `COPY --from` sigue la plataforma del destino; una etapa propia te deja
fijarla.

### El almacén de imágenes

Para guardar un índice con dos plataformas en tu equipo, Docker necesita el almacén de containerd. Las instalaciones nuevas de la 29 ya
lo usan:

```bash
docker info --format '{{.DriverStatus}}'
# [[driver-type io.containerd.snapshotter.v1]]
```

Si no lo tienes, el build multiplataforma con el builder `default` se rechaza. Dos salidas:

- un builder `docker-container`, y `--push` a un registro en lugar de cargar la imagen
- activar el almacén en la configuración del motor. Las imágenes que tenías dejan de verse hasta que vuelvas atrás: no lo hagas en
  mitad de una práctica

## 3. Cómo se usa

### Mirar el índice

```bash
docker image ls --tree s03-hello:1.0.0
# IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
# s03-hello:1.0.0      e308b1f042e3       20.2MB         9.48MB
# ├─ linux/amd64       0c492dfdbd16       15.3MB          4.6MB
# └─ linux/arm64       1315c04697bc       4.88MB         4.88MB
```

En un registro, sin descargar nada:

```bash
docker buildx imagetools inspect python:3.14.11-slim-trixie | grep Platform
```

Hazlo con tu imagen base **antes** de prometer una plataforma: si la base no la tiene, tú tampoco.

### Las entradas unknown/unknown

Al inspeccionar una imagen tuya aparecen manifiestos con plataforma `unknown/unknown`. Son las **procedencias**: documentos sobre cómo
se construyó, uno por plataforma. Llevan esa plataforma para que nadie intente ejecutarlos.

### Pedir una plataforma concreta

```bash
docker run --rm --platform linux/arm64 s03-hello:1.0.0      # falla sin emulación
docker image inspect --platform linux/arm64 s03-hello:1.0.0 --format '{{.Architecture}}'
# arm64
```

### Qué has probado

| Comprobación | Qué demuestra | Qué no |
|---|---|---|
| El índice tiene `linux/arm64` | Hay un manifiesto que dice arm64 | Que lo de dentro lo sea |
| `file` sobre el binario | Está compilado para arm64 | Que funcione |
| Ejecutarlo emulado | Arranca y hace su trabajo | Su rendimiento |
| Ejecutarlo en una máquina arm64 | Todo lo anterior | |

La primera fila no basta. Con `TARGETARCH` sin declarar, el índice promete arm64 y dentro hay un binario de amd64.

### Cuántas plataformas

Las que vayas a ejecutar. Cada una añade tiempo a cada build y otra cosa que probar. `linux/amd64,linux/arm64` cubre casi todo.

Verificado con Docker 29.10.2, buildx 0.39.1 y uv 0.14.0 en un equipo amd64 sin emulación, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Emular la compilación por defecto | El build pasa de segundos a minutos | `--platform=$BUILDPLATFORM` y compilación cruzada |
| `FROM --platform=linux/amd64` en la etapa final | En arm64 se ejecuta emulado o no arranca | Sin `--platform` en la última etapa |
| Usar `TARGETARCH` sin `ARG` | Llega vacío y compila para la máquina equivocada | Declararlo en la etapa que lo usa |
| Etiquetas `app:1-arm64` y `app:1-amd64` | Quien despliega tiene que elegir | Una etiqueta con su índice |
| Registrar emuladores en un host compartido | Cambia el kernel para todos | Compilación cruzada o un nodo arm64 |
| Publicar arm64 sin ejecutarlo nunca | Lo descubre el primer usuario | Una prueba en una máquina arm64 antes de anunciarlo |

## ✅ Checklist de Verificación

- [ ] Sé por qué falla `/bin/sh` y no el compilador
- [ ] Sé en qué etapa va `--platform=$BUILDPLATFORM` y en cuál no
- [ ] Sé qué pasa si olvido `ARG TARGETARCH`
- [ ] Sé qué plataforma trae `COPY --from=imagen`
- [ ] Sé qué son los manifiestos `unknown/unknown`
- [ ] Sé qué demuestra cada comprobación y qué no

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Secretos y SSH de build](03-secretos-y-ssh.md) | [Bake](05-bake.md) |
