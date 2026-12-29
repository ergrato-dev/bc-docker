# Proyecto — Dos servicios con bake

> Un repositorio, dos lenguajes, dos arquitecturas y un comando. Quien lo clone y tenga la clave obtiene las mismas imágenes que tú.



<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 🎯 Objetivo

Escribir los Dockerfile y el `docker-bake.hcl` de dos servicios, y demostrar con comandos que el build aprovecha la caché, no filtra su
secreto y produce imágenes para amd64 y arm64. **Tiempo estimado**: 2,5 h.

## 📦 Qué construyes

| Servicio | Lenguaje | Qué hace |
|---|---|---|
| `api` | Python con uv | API REST con `/`, `/health` y `/books`. En `/` enseña su versión y su sello |
| `probe` | Go | Pide una URL y termina con 0 si responde 200, o con 1 si no |

El **sello** es el de la [práctica 02](../2-practicas/02-secreto-de-build.md): un HMAC de la versión con la clave del equipo, calculado
durante el build. La clave es el secreto de build del proyecto.

El código ya funciona. Lo que falta es construirlo. En `starter/` hay catorce `TODO`:

```
starter/
├── docker-bake.hcl       TODO 13
├── .gitignore            TODO 1
├── api/
│   ├── .dockerignore     TODO 2
│   ├── Dockerfile        TODO 8 a 12
│   ├── pyproject.toml    versiones exactas; no necesitas cambiarlo
│   ├── uv.lock           generado; no se edita a mano
│   ├── seal.py           calcula el sello
│   └── app/main.py       TODO 14
└── probe/
    ├── .dockerignore     TODO 3
    ├── Dockerfile        TODO 4 a 7
    ├── go.mod
    └── main.go
```

Empieza por `probe`: es el de la [práctica 03](../2-practicas/03-multiplataforma-con-go.md) con un cache mount. Sigue con `api` y deja
el archivo de bake para el final.

### Python para otra arquitectura, sin emular

La API usa `pydantic-core`, que es una biblioteca compilada. La etapa de build corre en tu arquitectura y le pide a uv los paquetes del
destino con `--python-platform`. La etapa final solo copia. Está explicado en la
[teoría 04](../1-teoria/04-multiplataforma.md#y-con-python), incluida la trampa de `COPY --from`.

## ✅ Requisitos verificables

Ejecuta cada comando desde tu carpeta de entrega, con `bash`. Antes, crea la clave de laboratorio:

```bash
printf 'cambiame-s03\n' > seal_key.txt
```

**1. Lint limpio**: ni BuildKit ni hadolint avisan, y un aviso detendría el build.

```bash
docker buildx bake --check 2>&1 | grep -c 'no warnings found'
# 2
for d in api probe; do docker run --rm -i hadolint/hadolint:v2.17.0 < $d/Dockerfile; echo "$d: $?"; done
# api: 0
# probe: 0
head -qn1 api/Dockerfile probe/Dockerfile
# # check=error=true
# # check=error=true
```

**2. Un comando construye las dos imágenes para dos plataformas**:

```bash
docker buildx bake --progress=plain > bake.log 2>&1; echo "código $?"
# código 0
docker image ls --tree s03-api:1.0.0 | grep linux
# ├─ linux/amd64       795fc37dd859        196MB         47.3MB
# └─ linux/arm64       85bc2ac2ed83       47.4MB         47.4MB
docker image ls --tree s03-probe:1.0.0 | grep linux
# ├─ linux/amd64       97a65c364aab         15MB         3.38MB
# └─ linux/arm64       44449e1b7511       3.15MB         3.15MB
```

**3. Lo de arm64 es de arm64**, y no solo la etiqueta:

```bash
docker create --platform linux/arm64 --name s03-arm s03-api:1.0.0 > /dev/null
docker export s03-arm | tar -t | grep '_pydantic_core.*so$'
# app/.venv/lib/python3.14/site-packages/pydantic_core/_pydantic_core.cpython-314-aarch64-linux-gnu.so
docker rm s03-arm > /dev/null
```

**4. La API está sana, corre sin root y la sonda lo confirma**. `--network container:` mete a la sonda en la red de la API; las redes
son de la semana 05.

```bash
docker run -d --name s03-api -p 127.0.0.1:8003:8000 s03-api:1.0.0 > /dev/null; sleep 5
docker inspect s03-api --format '{{.State.Health.Status}}'
# healthy
docker exec s03-api id -u
# 10001
docker run --rm --network container:s03-api s03-probe:1.0.0 http://127.0.0.1:8000/health; echo "código $?"
# probe 1.0.0 OK 200 OK
# código 0
docker run --rm --network container:s03-api s03-probe:1.0.0 http://127.0.0.1:8000/nada; echo "código $?"
# probe 1.0.0 FALLO 404 Not Found
# código 1
```

**5. El sello es auténtico**: coincide con el que calculas tú con la clave.

```bash
curl -s http://127.0.0.1:8003/ | jq -r .seal
# 679d8e0a62aafb5dbfd3d38d2712b8bdd9027a0fdd9aee8ede701e1996d06336
docker run --rm -v "$PWD":/w:ro -w /w python:3.14.11-slim-trixie python api/seal.py seal_key.txt 1.0.0
# 679d8e0a62aafb5dbfd3d38d2712b8bdd9027a0fdd9aee8ede701e1996d06336
docker rm -f s03-api > /dev/null
```

**6. La clave no está en ningún sitio, y sin ella no se construye**:

```bash
mkdir /tmp/s03-img && docker save s03-api:1.0.0 | tar -x -C /tmp/s03-img
for f in /tmp/s03-img/blobs/sha256/*; do zcat -f "$f" | grep -qa 'cambiame-s03' && echo "ENCONTRADA en $f"; done; echo "fin"
# fin
rm -r /tmp/s03-img
docker buildx bake --print 2> /dev/null | grep -c cambiame
# 0
docker build --build-arg APP_VERSION=9.9.9 api 2>&1 | tail -1
# ERROR: failed to build: failed to solve: secret seal_key: not found
git check-ignore seal_key.txt .buildcache
# seal_key.txt
# .buildcache
```

La versión 9.9.9 es a propósito: es una que nunca construiste. Con 1.0.0 el paso saldría de la caché y no pediría la clave.

**7. Una versión nueva no reinstala nada**:

```bash
VERSION=1.0.1 docker buildx bake --progress=plain > bake.log 2>&1
grep -cE 'Prepared|Installed' bake.log
# 0
```

**8. Una dependencia distinta solo descarga lo que falta**:

```bash
cp api/pyproject.toml api/uv.lock /tmp/
sed -i.bak 's/uvicorn==0.58.0/uvicorn==0.57.0/' api/pyproject.toml && rm api/pyproject.toml.bak
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD/api":/app -w /app -e UV_CACHE_DIR=/tmp/uv \
  ghcr.io/astral-sh/uv:0.14.0-python3.14-trixie-slim uv lock 2>&1 | tail -1
# Updated uvicorn v0.58.0 -> v0.57.0
docker buildx bake --progress=plain api > bake.log 2>&1
grep -E 'Prepared|Installed' bake.log | cut -d' ' -f3-
# Prepared 1 package in 57ms
# Installed 14 packages in 150ms
# Prepared 1 package in 63ms
# Installed 14 packages in 96ms
mv /tmp/pyproject.toml /tmp/uv.lock api/
```

**9. En una máquina nueva, la caché exportada evita el trabajo**:

```bash
docker buildx bake > /dev/null 2>&1
docker buildx create --name s03-builder --driver docker-container \
  --driver-opt image=moby/buildkit:v0.35.2 > /dev/null
docker buildx bake --builder s03-builder --progress=plain > bake.log 2>&1; echo "código $?"
# código 0
grep -cE 'Prepared|Installed' bake.log
# 0
docker buildx rm s03-builder
# s03-builder removed
```

Al terminar, borra lo que creaste:

```bash
docker image rm s03-api:1.0.0 s03-api:1.0.1 s03-probe:1.0.0 s03-probe:1.0.1
rm -rf .buildcache bake.log
```

## 🎨 Criterios de calidad

- Cada bloque de los Dockerfile lleva un comentario que dice **por qué** está ahí o por qué va en ese orden
- Las etapas finales no tienen ningún `RUN`
- La versión está escrita en un solo sitio, y una mal formada se rechaza
- Lo común a los dos targets está en un target heredado
- Los cache mounts llevan un `id` propio
- Si ignoras una regla de lint, su razón está al lado

## 💡 Adaptación a tu dominio

El dominio te lo asigna el instructor. Cambia el nombre de la API, el recurso con su ruta y al menos dos registros inventados. No hace
falta añadir dependencias ni tocar el código de la sonda.

Los nombres `s03-api`, `s03-probe` y `seal_key` no cambian, para que los comandos de arriba sirvan tal cual.

## 🚦 Cómo entregarlo

Un repositorio con la estructura del `starter/`, más `README.md` y `USO-IA.md`. Sin `seal_key.txt`, sin `.buildcache/` y sin `bake.log`.

En el README respondes, con tus palabras:

1. ¿Qué etapa de tu `api/Dockerfile` se ejecuta en tu arquitectura y cuál en la del destino? ¿Cómo lo ves en la salida del build?
2. Cambia el contenido de `seal_key.txt` y vuelve a construir. ¿Cambia el sello? Explica por qué y qué comando lo corrige.
3. Los requisitos 7, 8 y 9 usan tres cachés distintas. Di cuál es cada una y qué requisito fallaría si quitaras el cache mount.

En la sustentación construyes las imágenes, el instructor cambia una línea de un Dockerfile o del archivo de bake y tú predices qué
requisito fallará.

## 🧯 Errores comunes

| Síntoma | Causa | Solución |
|---|---|---|
| `uv: Exec format error` | `COPY --from` trajo el uv del destino | Una etapa para uv con `--platform=$BUILDPLATFORM` |
| `exec /bin/sh: exec format error` | Hay un `RUN` en una etapa del destino | Pásalo a la etapa de build |
| El requisito 3 enseña `x86_64` | Falta `--python-platform`, o `ARG TARGETARCH` | Revisa el `TODO 10` |
| `failed to stat seal_key.txt` | No creaste la clave, o lanzas bake desde otra carpeta | El comando del principio, en la raíz del proyecto |
| `local cache import … skipped` | Aún no hay caché exportada | Es normal la primera vez |
| Líneas `ingest ref … is locked: unavailable` | Dos plataformas usan a la vez la misma capa de la caché `local` | Si el código de salida es 0, ignóralas |
| `Installed` aparece en el requisito 7 | `ARG APP_VERSION` está antes de instalar | Decláralo justo antes del sello |
| El sello no cambia ni repitiendo la etapa `build` | El `COPY --from=build` de la etapa final salió de la caché | [Teoría 03](../1-teoria/03-secretos-y-ssh.md#el-secreto-y-la-caché) |
| `/app/seal.txt` no existe al arrancar | No lo copiaste a la etapa final | `COPY --from=build` |

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 05 — hadolint y build checks](../2-practicas/05-hadolint-y-build-checks.md) | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
