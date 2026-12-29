# Práctica 04 — Multi-stage con Go

> Reduces una imagen de 490 MB a 15 sin perder nada que el programa necesite. Por el camino te pasas de pequeño y ves qué se rompe.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Separar la compilación de la imagen que se publica
- Construir tres imágenes finales desde un mismo Dockerfile
- Entender por qué `scratch` falla con HTTPS y distroless no
- Diagnosticar un contenedor que no tiene shell

## 📋 Antes de empezar

- [Teoría 06](../1-teoria/06-multi-stage-e-imagen-base.md) leída
- Conexión a internet: el programa hace peticiones HTTPS
- No necesitas Go instalado, ni saber Go

---

## Paso 1: El programa

**Por qué**: es un comprobador de URL. Recibe una dirección, la pide y escribe el resultado. Termina con 0 si hubo respuesta y con 1
si falló. Con HTTPS necesita algo más que su propio código, y eso lo hace interesante.

**Comando**:

```bash
mkdir -p ~/s02/04-multi-stage && cd ~/s02/04-multi-stage
printf 'module example.com/check\n\ngo 1.26.0\n' > go.mod
cat > main.go <<'EOF'
package main

import (
	"fmt"
	"net/http"
	"os"
	"time"
)

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "uso: check URL")
		os.Exit(2)
	}
	client := http.Client{Timeout: 10 * time.Second}
	res, err := client.Get(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, "FALLO:", err)
		os.Exit(1)
	}
	defer res.Body.Close()
	fmt.Println(res.Status, os.Args[1])
}
EOF
printf '*\n!go.mod\n!main.go\n' > .dockerignore
```

**Verifica**:

```bash
ls -A
# .dockerignore  go.mod  main.go
```

---

## Paso 2: Una sola etapa

**Por qué**: es el punto de partida, y lo que harías sin conocer multi-stage. La primera vez descarga la imagen de Go.

**Comando**:

```bash
cat > Dockerfile.single <<'EOF'
FROM golang:1.26.12-alpine
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -o /check .
ENTRYPOINT ["/check"]
EOF
docker build -q -f Dockerfile.single -t s02-check:single .
docker run --rm s02-check:single https://docs.docker.com
# 200 OK https://docs.docker.com
```

**Verifica**: qué viaja con tu programa.

```bash
docker image ls s02-check:single --format '{{.Size}}'
# 490MB
docker run --rm --entrypoint sh s02-check:single -c 'ls -lh /check; which go apk; id -u'
# -rwxr-xr-x    1 root     root        8.1M Dec 29 06:05 /check
# /usr/local/go/bin/go
# /sbin/apk
# 0
```

El programa son 8 MB. El resto son el compilador, el gestor de paquetes y un shell, disponibles para quien consiga entrar. Y como
root.

---

## Paso 3: Dos etapas

**Por qué**: la segunda etapa empieza de cero y solo recibe el binario. `-ldflags="-s -w"` quita la información de depuración, y
`-trimpath`, las rutas de tu build.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM golang:1.26.12-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /check .

FROM alpine:3.25.1 AS alpine
COPY --from=build /check /check
USER 65532:65532
ENTRYPOINT ["/check"]
EOF
docker build -q --target alpine -t s02-check:alpine .
docker run --rm s02-check:alpine https://docs.docker.com
# 200 OK https://docs.docker.com
```

**Verifica**: de 490 MB a 21, sin el código fuente y sin root.

```bash
docker image ls s02-check:alpine --format '{{.Size}}'
# 21.4MB
docker run --rm --entrypoint sh s02-check:alpine -c 'which go; ls /src; id -u'
# ls: /src: No such file or directory
# 65532
```

---

## Paso 4: Pasarse de pequeño

**Por qué**: si el binario no depende de ninguna biblioteca, ¿para qué Alpine? `scratch` es una imagen vacía. La etapa se llama `bare`
porque `scratch` es un nombre reservado.

**Comando**:

```bash
cat >> Dockerfile <<'EOF'

FROM scratch AS bare
COPY --from=build /check /check
USER 65532:65532
ENTRYPOINT ["/check"]
EOF
docker build -q --target bare -t s02-check:bare .
docker image ls s02-check:bare --format '{{.Size}}'
# 8.39MB
```

**Verifica**: predice si funcionará. Después, ejecútalo.

```bash
docker run --rm s02-check:bare https://docs.docker.com; echo "código $?"
# FALLO: Get "https://docs.docker.com": tls: failed to verify certificate: x509: certificate signed by unknown authority
# código 1
```

El programa arranca y habla por red. Lo que falta es la lista de autoridades de certificación, un archivo que toda distribución trae y
en el que nunca piensas. Sin ella, ningún certificado es de confianza.

---

## Paso 5: El punto medio

**Por qué**: distroless static trae certificados, zonas horarias y un usuario sin privilegios, y nada más. No tiene etiquetas con
versión, así que se fija por digest.

**Comando**:

```bash
cat >> Dockerfile <<'EOF'

FROM gcr.io/distroless/static-debian13:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5 AS distroless
COPY --from=build /check /check
ENTRYPOINT ["/check"]
EOF
docker build -q --target distroless -t s02-check:distroless .
docker run --rm s02-check:distroless https://docs.docker.com; echo "código $?"
# 200 OK https://docs.docker.com
# código 0
```

**Verifica**: no escribiste `USER`. ¿Con quién corre?

```bash
docker image inspect s02-check:distroless --format '{{.Config.User}}'
# 65532
docker image ls s02-check --format '{{.Tag}} {{.Size}}' | sort
# alpine 21.4MB
# bare 8.39MB
# distroless 15MB
# single 490MB
```

El usuario se hereda de la imagen base, igual que se hereda root cuando la base no dice nada.

---

## Paso 6: Qué etapas se construyen

**Por qué**: el Dockerfile tiene cuatro etapas, pero BuildKit solo ejecuta las que hacen falta para la que pides.

**Comando**:

```bash
docker build --progress=plain --target distroless -t s02-check:distroless . 2>&1 | grep -oE '\[(build|alpine|bare|distroless) [0-9]/[0-9]\]' | sort -u
# [build 1/4]
# [build 2/4]
# [build 3/4]
# [build 4/4]
# [distroless 1/2]
# [distroless 2/2]
```

`alpine` y `bare` no aparecen. Sin `--target` se construye la última etapa del archivo.

**Verifica**: ¿qué imagen obtienes si no escribes `--target`?

```bash
docker build -q -t s02-check:default .
docker image inspect s02-check:default --format '{{.Config.User}} {{len .RootFS.Layers}} capas'
# 65532 14 capas
```

Es distroless. Tenla en cuenta al reordenar un Dockerfile: la última etapa es la que se publica por defecto.

---

## Paso 7: Diagnosticar sin shell

**Por qué**: el precio de una imagen mínima. Averigua cómo se mira dentro antes de necesitarlo con prisa.

**Comando**:

```bash
docker run --rm --entrypoint sh s02-check:distroless -c id 2>&1 | grep -o 'exec: .*'
# exec: "sh": executable file not found in $PATH
```

Copiar archivos no necesita shell. Funciona incluso con el contenedor sin arrancar:

```bash
docker create --name s02-look s02-check:distroless
docker cp s02-look:/etc/passwd - | tar -xO
# root:x:0:0:root:/root:/sbin/nologin
# nobody:x:65534:65534:nobody:/nonexistent:/sbin/nologin
# nonroot:x:65532:65532:nonroot:/home/nonroot:/sbin/nologin
```

**Verifica**: encuentra el archivo que le faltaba a `bare`.

```bash
docker export s02-look | tar -t | grep 'ca-certificates.crt'
# etc/ssl/certs/ca-certificates.crt
docker rm s02-look
```

---

## ✅ Resultado

- [ ] Tienes la misma herramienta en 490, 21,4, 15 y 8,39 MB
- [ ] Sabes explicar por qué la más pequeña no sirve
- [ ] Sabes qué se copió entre etapas y qué no
- [ ] Sabes qué etapa se publica si nadie lo dice
- [ ] Sabes sacar un archivo de una imagen sin shell

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `exec /check: no such file or directory`, y el archivo está | El binario es dinámico y falta su cargador | Compila con `CGO_ENABLED=0` |
| `target stage "…" could not be found` | El nombre de `--target` no coincide con el del `AS` | `grep AS Dockerfile` |
| `FALLO: … context deadline exceeded` o `no such host` | No hay red o la bloquea un proxy | Prueba con `curl https://docs.docker.com` en tu equipo |
| `x509` también con Alpine | Tu red intercepta HTTPS con un certificado propio | Es de tu red: prueba desde otra |
| `exec format error` | La imagen se construyó para otra arquitectura | Reconstruye en tu equipo; lo verás en la semana 03 |

## 🧹 Limpieza

```bash
docker image rm s02-check:single s02-check:alpine s02-check:bare s02-check:distroless s02-check:default
docker image rm golang:1.26.12-alpine
```

La segunda línea libera casi 480 MB. Si ya usabas esa imagen para otra cosa, no la borres.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 03 — Contexto y .dockerignore](03-contexto-y-dockerignore.md) | [Práctica 05 — Optimizar Python con uv](05-optimizar-python-con-uv.md) |
