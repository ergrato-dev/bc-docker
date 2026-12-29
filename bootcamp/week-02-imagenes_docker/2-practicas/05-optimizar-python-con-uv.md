# Práctica 05 — Optimizar Python con uv

> Partes de una imagen que funciona, pesa 1,7 GB y tarda en cada cambio. En cuatro versiones aplicas lo de toda la semana, y mides
> cada una para saber qué aportó.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Generar un `uv.lock` sin instalar uv ni Python en tu equipo
- Medir tamaño, build completo y reconstrucción de cuatro versiones
- Separar qué mejora da ordenar, cuál da la imagen base y cuál el multi-stage
- Comprobar que un lock desactualizado detiene el build

## 📋 Antes de empezar

- [Teoría 05](../1-teoria/05-capas-y-cache.md) y [teoría 06](../1-teoria/06-multi-stage-e-imagen-base.md) leídas
- El puerto 8000 libre y unos 3 GB de disco

---

## Paso 1: El proyecto y su lock

**Por qué**: `pyproject.toml` dice qué quieres; `uv.lock`, las versiones exactas de todo. `exclude-newer` descarta lo publicado después
de esa fecha, para no estrenar versiones de hace dos días.

**Comando**:

```bash
mkdir -p ~/s02/05-uv/app && cd ~/s02/05-uv
cat > pyproject.toml <<'EOF'
[project]
name = "s02-uv"
version = "1.0.0"
requires-python = ">=3.14"
dependencies = [
  "fastapi==0.168.3",
  "uvicorn==0.58.0",
]

[dependency-groups]
dev = ["pytest==9.1.1"]

[tool.uv]
exclude-newer = "2026-12-21T00:00:00Z"
EOF
cat > app/main.py <<'EOF'
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Hola desde uv"}


@app.get("/health")
def read_health() -> dict[str, str]:
    return {"status": "ok"}
EOF
printf '*\n!pyproject.toml\n!uv.lock\n!app/\n**/__pycache__\n' > .dockerignore
```

Genera el lock con uv dentro de un contenedor. `-v` monta tu carpeta para que el archivo quede en ella (los montajes son de la semana
06) y `-u` hace que sea tuyo y no de root:

```bash
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD":/app -w /app -e UV_CACHE_DIR=/tmp/uv \
  ghcr.io/astral-sh/uv:0.14.0-python3.14-trixie-slim uv lock
# Using CPython 3.14.11 interpreter at: /usr/local/bin/python3
# Resolved 21 packages in 1.12s
```

**Verifica**:

```bash
grep -c '^name = ' uv.lock
# 21
```

Pediste tres paquetes. Los demás son dependencias de esos tres, más tu propio proyecto.

---

## Paso 2: Preparar la medición

**Por qué**: sin medir, optimizar es opinar. La función construye desde cero, cambia una línea de código, reconstruye y enseña el
tamaño. Las imágenes base se descargan antes para no contar tu conexión.

**Comando**:

```bash
docker pull -q python:3.14.11
docker pull -q python:3.14.11-slim-trixie
docker pull -q ghcr.io/astral-sh/uv:0.14.0

measure() {
  tag=$1; file=$2
  echo "== versión $tag"
  start=$(date +%s); docker build -q --no-cache -f "$file" -t "s02-uv:$tag" . > /dev/null
  echo "build completo: $(( $(date +%s) - start )) s"
  echo "# cambio $tag" >> app/main.py
  start=$(date +%s); docker build -q -f "$file" -t "s02-uv:$tag" . > /dev/null
  echo "tras cambiar el código: $(( $(date +%s) - start )) s"
  docker image ls "s02-uv:$tag" --format 'tamaño: {{.Size}}'
}
```

**Verifica**:

```bash
type measure | head -1
# measure is a function
```

En zsh dirá `measure is a shell function`.

---

## Paso 3: Versión 1, la que funciona

**Por qué**: es lo que sale al escribir lo primero que se te ocurre: imagen completa y copiarlo todo.

**Comando**:

```bash
cat > Dockerfile.1 <<'EOF'
FROM python:3.14.11
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY . .
RUN uv sync --locked
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
measure 1 Dockerfile.1
# == versión 1
# build completo: 10 s
# tras cambiar el código: 6 s
# tamaño: 1.71GB
```

Tus segundos serán otros. Lo que cuenta es compararlos entre versiones.

**Verifica**: anota los tres números en una tabla como la del paso 7.

---

## Paso 4: Versión 2, el orden

**Por qué**: el código cambia a cada rato y las dependencias no. Mismas instrucciones, en otro orden.

**Comando**:

```bash
cat > Dockerfile.2 <<'EOF'
FROM python:3.14.11
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked
COPY app/ ./app/
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
measure 2 Dockerfile.2
# == versión 2
# build completo: 6 s
# tras cambiar el código: 1 s
# tamaño: 1.71GB
```

**Verifica**: el tamaño no cambió. Ordenar ahorra tiempo, no espacio. Comprueba que la instalación sale de la caché:

```bash
echo '# otro cambio' >> app/main.py
docker build --progress=plain -f Dockerfile.2 -t s02-uv:2 . 2>&1 | grep -A1 '\] RUN'
# #10 [stage-0 5/6] RUN uv sync --locked
# #10 CACHED
```

---

## Paso 5: Versión 3, la base

**Por qué**: la imagen completa trae compiladores que no usas. `--no-dev` deja fuera pytest, y `--no-cache`, las descargas de uv.

**Comando**:

```bash
cat > Dockerfile.3 <<'EOF'
FROM python:3.14.11-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache
COPY app/ ./app/
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
measure 3 Dockerfile.3
# == versión 3
# build completo: 6 s
# tras cambiar el código: 1 s
# tamaño: 258MB
```

`--no-sync` evita que `uv run` revise e instale dependencias cada vez que arranca el contenedor.

**Verifica**: `slim` ocupa 182 MB. ¿Qué es lo más grande de lo que añadiste tú?

```bash
docker history s02-uv:3 --format '{{.Size}}\t{{.CreatedBy}}' | grep MB | head -2 | cut -c1-60
# 12.5MB	RUN /bin/sh -c uv sync --locked --no-dev --n…
# 43.7MB	COPY /uv /usr/local/bin/uv # buildkit
```

El propio uv, que solo sirvió para instalar.

---

## Paso 6: Versión 4, dos etapas y sin root

**Por qué**: uv solo hace falta para instalar. La etapa final recibe el entorno ya hecho, en la **misma ruta**, porque los scripts de
`.venv` la llevan escrita dentro.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM python:3.14.11-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
# never: usa el Python de la imagen, no descargues otro
ENV UV_PYTHON_DOWNLOADS=never UV_COMPILE_BYTECODE=1
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

FROM python:3.14.11-slim-trixie
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /app/.venv ./.venv
COPY app/ ./app/
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --start-interval=1s \
  CMD ["python", "-c", "import urllib.request as r; r.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
measure 4 Dockerfile
# == versión 4
# build completo: 5 s
# tras cambiar el código: 1 s
# tamaño: 206MB
```

- `PATH` con `.venv/bin` delante hace innecesario `uv run`.
- `UV_COMPILE_BYTECODE=1` compila los `.py` al construir, no en cada arranque.
- La salud se comprueba con Python porque `slim` no trae `curl` ni `wget`.

**Verifica**: responde, está sana, no es root y para rápido.

```bash
docker run -d --name s02-uv -p 127.0.0.1:8000:8000 s02-uv:4
sleep 5
curl -s http://127.0.0.1:8000/; echo
# {"message":"Hola desde uv"}
docker inspect s02-uv --format '{{.State.Health.Status}}'
# healthy
docker exec s02-uv id -u
# 10001
docker exec s02-uv python -c 'import pytest' 2>&1 | tail -1
# ModuleNotFoundError: No module named 'pytest'
docker stop s02-uv && docker inspect s02-uv --format '{{.State.ExitCode}}'
# s02-uv
# 0
```

---

## Paso 7: Leer los números

**Por qué**: cada versión cambió una cosa, así que cada diferencia tiene un único responsable.

**Comando**: completa la tabla con tus medidas. Estas son las de un equipo de prueba, cronometradas con décimas:

| Versión | Qué cambió | Build completo | Tras cambiar código | DISK USAGE | CONTENT SIZE |
|:--:|---|--:|--:|--:|--:|
| 1 | Punto de partida | 10,1 s | 6,0 s | 1,71 GB | 441 MB |
| 2 | Orden | 6,4 s | 1,0 s | 1,71 GB | 441 MB |
| 3 | `slim`, sin dev ni caché | 6,0 s | 1,2 s | 258 MB | 66,4 MB |
| 4 | Dos etapas | 5,0 s | 0,6 s | 206 MB | 49,7 MB |

**Verifica**: responde con la tabla delante.

- ¿Qué cambio mejoró más el tiempo de reconstruir? ¿Y el tamaño?
- El build completo de las versiones 1 y 2 hace el mismo trabajo y no tardó lo mismo. ¿Qué te dice eso sobre medir una sola vez?
- La versión 4 solo quita 52 MB a la 3. ¿Qué más quitó que no se mide en megas?

---

## Paso 8: El lock manda

**Por qué**: alguien cambia una versión en `pyproject.toml` y olvida actualizar el lock. `--locked` lo descubre en el build y no en
producción.

**Comando**:

```bash
sed -i.bak 's/uvicorn==0.58.0/uvicorn==0.57.0/' pyproject.toml
docker build --progress=plain . 2>&1 | grep -oE '(error|hint): .*' | sort -u
# error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
# hint: To update the lockfile, run `uv lock`.
mv pyproject.toml.bak pyproject.toml
```

**Verifica**: con el archivo original vuelve a construir.

```bash
docker build -q -t s02-uv:4 . > /dev/null; echo "código $?"
# código 0
```

---

## ✅ Resultado

- [ ] Tienes cuatro imágenes de la misma aplicación y una tabla con tus medidas
- [ ] Sabes qué ahorra tiempo y qué ahorra espacio
- [ ] La versión 4 corre como 10001, está sana y termina con código 0
- [ ] Sabes por qué el `.venv` se copia a la misma ruta
- [ ] Viste fallar un build por un lock desactualizado

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `"/uv.lock": not found` | No generaste el lock, o el `.dockerignore` no lo permite | Repite el paso 1 |
| `uv.lock` es de root | Faltó `-u` al generarlo | `sudo chown "$(id -u):$(id -g)" uv.lock` |
| `exec: "uvicorn": executable file not found` | El `PATH` no incluye `.venv/bin` | Revisa el `ENV` de la segunda etapa |
| `curl: (52) Empty reply from server` o conexión rechazada | Uvicorn escucha en `127.0.0.1` dentro del contenedor | `--host 0.0.0.0` |
| La versión 1 tarda poco al reconstruir | No cambió ningún archivo | Comprueba que `app/main.py` tiene el comentario nuevo |

## 🧹 Limpieza

```bash
docker rm -f s02-uv
docker image rm s02-uv:1 s02-uv:2 s02-uv:3 s02-uv:4
docker image rm python:3.14.11 ghcr.io/astral-sh/uv:0.14.0-python3.14-trixie-slim
```

La última línea libera casi 2 GB. Si ya usabas esas imágenes para otra cosa, no las borres.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 04 — Multi-stage con Go](04-multi-stage-con-go.md) | [Proyecto — API optimizada](../3-proyecto/README.md) |
