# Práctica 01 — Cache mount medido con uv

> Añades una dependencia y el build descarga otra vez las que ya tenía. Mides cuánto cuesta, lo arreglas con una línea y después
> llevas la caché a un builder recién creado, que es lo que se encuentra un servidor de integración continua.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Medir qué se repite al cambiar el lock, con y sin cache mount
- Comprobar dónde vive un cache mount y que no engorda la imagen
- Exportar la caché a una carpeta e importarla en un builder vacío
- Saber por qué `--no-cache` no sirve para medir un cache mount

## 📋 Antes de empezar

- [Teoría 01](../1-teoria/01-buildkit-y-buildx.md) y [teoría 02](../1-teoria/02-cache-mounts-y-cache-externa.md) leídas
- Sabes qué hacen `uv.lock` y `uv sync --locked`:
  [práctica 05 de la semana 02](../../week-02-imagenes_docker/2-practicas/05-optimizar-python-con-uv.md)
- Unos 2 GB de disco

---

## Paso 1: El proyecto y su lock

**Por qué**: pandas y numpy suman 26 MB de descarga. Con paquetes grandes la diferencia se ve sin cronómetro.

**Comando**:

```bash
mkdir -p ~/s03/01-cache/app && cd ~/s03/01-cache
cat > pyproject.toml <<'EOF'
[project]
name = "s03-report"
version = "1.0.0"
requires-python = ">=3.14"
dependencies = [
  "pandas==3.1.2",
]

[tool.uv]
exclude-newer = "2026-12-21T00:00:00Z"
EOF
cat > app/main.py <<'EOF'
import pandas as pd

sales = pd.DataFrame({"product": ["pan", "café", "pan"], "units": [3, 2, 5]})
print(sales.groupby("product")["units"].sum().to_string())
EOF
printf '*\n!pyproject.toml\n!uv.lock\n!app/\n**/__pycache__\n' > .dockerignore

lock() {
  docker run --rm -u "$(id -u):$(id -g)" -v "$PWD":/app -w /app -e UV_CACHE_DIR=/tmp/uv \
    ghcr.io/astral-sh/uv:0.14.0-python3.14-trixie-slim uv lock
}
lock
# Using CPython 3.14.11 interpreter at: /usr/local/bin/python3
# Resolved 5 packages in 360ms
```

**Verifica**:

```bash
grep -c '^name = ' uv.lock
# 5
```

---

## Paso 2: Sin cache mount

**Por qué**: necesitas el punto de partida. Es el Dockerfile de dos etapas de la semana 02, bien ordenado.

**Comando**:

```bash
docker pull -q python:3.14.11-slim-trixie
docker pull -q ghcr.io/astral-sh/uv:0.14.0
cat > Dockerfile.1 <<'EOF'
FROM python:3.14.11-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

FROM python:3.14.11-slim-trixie
ENV PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=build /app/.venv ./.venv
COPY app/ ./app/
USER 10001:10001
CMD ["python", "app/main.py"]
EOF

measure() {
  docker build --progress=plain -f "$1" -t "$2" . 2>&1 | grep -E 'Prepared|Installed'
}
measure Dockerfile.1 s03-report:1
# #11 21.47 Prepared 4 packages in 21.04s
# #11 21.56 Installed 4 packages in 82ms
```

`Prepared` es descargar y desempaquetar; `Installed`, copiar al entorno. Tus segundos dependen de tu conexión.

**Verifica**:

```bash
docker run --rm s03-report:1
# product
# café    2
# pan     8
```

---

## Paso 3: Con cache mount

**Por qué**: el montaje conserva la carpeta de descargas de uv entre un build y otro, fuera de la imagen.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM python:3.14.11-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
# copy: el cache mount es otro sistema de archivos y no admite enlaces duros
ENV UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,id=s03-uv,target=/root/.cache/uv \
    uv sync --locked --no-dev

FROM python:3.14.11-slim-trixie
ENV PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=build /app/.venv ./.venv
COPY app/ ./app/
USER 10001:10001
CMD ["python", "app/main.py"]
EOF
measure Dockerfile s03-report:2
# #11 20.82 Prepared 4 packages in 20.45s
# #11 21.69 Installed 4 packages in 871ms
```

Cambiaron dos cosas: el `RUN` lleva `--mount` y ya no lleva `--no-cache`, que le prohibía a uv guardar descargas. La primera vez no
ganas nada, porque la caché está vacía.

**Verifica**: el montaje existe y es de tu builder.

```bash
docker buildx du --filter type=exec.cachemount --filter 'description~=s03-uv' --verbose | grep -E 'Size|Description'
# Size:         107.5MB
# Description:  cached mount /root/.cache/uv from exec /bin/sh -c uv sync --locked --no-dev with id "/s03-uv"
```

---

## Paso 4: Añade una dependencia

**Por qué**: es el caso que la caché de capas no resuelve. El lock cambia, el `RUN` se repite, y la pregunta es cuánto repite.

**Comando**:

```bash
cp pyproject.toml pyproject.before && cp uv.lock uv.before
sed -i.bak 's/  "pandas==3.1.2",/  "pandas==3.1.2",\n  "fastapi==0.168.3",/' pyproject.toml && rm pyproject.toml.bak
lock 2>&1 | grep Resolved
# Resolved 16 packages in 2.03s
measure Dockerfile.1 s03-report:1
# #11 24.95 Prepared 15 packages in 21.58s
# #11 25.04 Installed 15 packages in 85ms
measure Dockerfile s03-report:2
# #11 1.735 Prepared 11 packages in 1.54s
# #11 2.652 Installed 15 packages in 915ms
```

Los dos instalan 15 paquetes. El primero los prepara todos; el segundo, solo los 11 que no tenía.

**Verifica**: la caché no está en la imagen. Las dos pesan lo mismo:

```bash
docker image ls s03-report
# IMAGE          ID             DISK USAGE   CONTENT SIZE   EXTRA
# s03-report:1   b4366052680d        328MB         74.5MB
# s03-report:2   4be21e10b2fa        328MB         74.5MB
```

Completa la tabla con tus números:

| Versión | Primer build | Tras añadir una dependencia | Paquetes preparados |
|---|--:|--:|--:|
| 1, sin montaje | 21,0 s | 21,6 s | 15 |
| 2, con montaje | 20,5 s | 1,5 s | 11 |

---

## Paso 5: La trampa de --no-cache

**Por qué**: es lo primero que se prueba para medir, y da la conclusión equivocada.

**Comando**:

```bash
docker build --no-cache --progress=plain . 2>&1 | grep Prepared
# #12 24.33 Prepared 15 packages in 20.28s
```

`--no-cache` no solo repite los pasos: también les da un cache mount vacío. Para forzar el `RUN` y conservar el montaje, cambia una de
sus entradas, como hiciste con el lock.

**Verifica**: repítelo. Vuelve a preparar los 15, aunque acaba de descargarlos.

---

## Paso 6: Un builder nuevo empieza de cero

**Por qué**: el servidor que construye tu proyecto suele ser una máquina recién creada. Lo imitas con un builder aparte, sin cambiar
el que usas por defecto.

**Comando**:

```bash
new_builder() {
  docker buildx rm s03-builder 2> /dev/null
  docker buildx create --name s03-builder --driver docker-container \
    --driver-opt image=moby/buildkit:v0.35.2 --bootstrap
}
new_builder
docker buildx build --builder s03-builder --progress=plain \
  --cache-to type=local,dest=/tmp/s03-cache,mode=max . 2>&1 | grep -E 'Prepared|WARNING'
# #12 23.69 Prepared 15 packages in 19.76s
# WARNING: No output specified with docker-container driver. Build result will only remain in the build cache. …
```

Descargó los 15 paquetes: el cache mount del builder `default` no es suyo. El aviso dice que el resultado se quedó en su caché, porque
no pediste `--load` ni `--push`. Aquí solo interesa la caché.

**Verifica**: la caché exportada es una carpeta con capas. Y tu builder por defecto, el del asterisco, sigue siendo el mismo.

```bash
du -sh /tmp/s03-cache
# 119M	/tmp/s03-cache
docker buildx ls | grep '\*'
# default*           docker
```

---

## Paso 7: Importar la caché

**Por qué**: destruyes el builder y creas otro. Es la segunda ejecución en otra máquina, y ahora trae la caché consigo.

**Comando**:

```bash
new_builder
echo '# cambio' >> app/main.py
docker buildx build --builder s03-builder --progress=plain \
  --cache-from type=local,src=/tmp/s03-cache . 2>&1 | grep -A1 -E '\] RUN|COPY app/'
# #11 [build 5/5] RUN --mount=type=cache,id=s03-uv,target=/root/.cache/uv     uv sync --locked --no-dev
# #11 CACHED
# --
# #15 [stage-1 4/4] COPY app/ ./app/
# #15 DONE 0.8s
```

El builder nunca había visto este proyecto y solo repitió la copia del código que cambiaste.

**Verifica**: ahora cambia el lock y mira qué no viajó.

```bash
cp pyproject.before pyproject.toml && cp uv.before uv.lock
docker buildx build --builder s03-builder --progress=plain \
  --cache-from type=local,src=/tmp/s03-cache . 2>&1 | grep Prepared
# #12 21.67 Prepared 4 packages in 18.45s
```

pandas y numpy estaban en el cache mount del otro builder, y los cache mounts no se exportan. La caché externa ahorra pasos enteros;
el cache mount, descargas dentro de un paso.

---

## ✅ Resultado

- [ ] Tienes la tabla del paso 4 con tus medidas
- [ ] Sabes qué hace `id` en un cache mount y por qué lleva el nombre del proyecto
- [ ] Sabes por qué `--no-cache` engaña al medir
- [ ] Construiste en un builder vacío sin repetir la instalación
- [ ] Sabes decir qué viaja en la caché externa y qué no

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `measure` no imprime nada | El paso salió de la caché de capas | Es normal si repites sin cambiar el lock |
| La versión 2 prepara los 15 paquetes | `id` o `target` no coinciden con los del build anterior | Compara la línea `--mount` con la del paso 3 |
| `warning: Failed to hardlink files` | Falta `UV_LINK_MODE=copy` | Revisa el `ENV` de la primera etapa |
| `existing instance for "s03-builder"` | El builder ya existía | `docker buildx rm s03-builder` y repite |
| `could not read /tmp/s03-cache/index.json` | No se exportó la caché | Repite el paso 6. Sin caché que importar, el build sigue |

## 🧹 Limpieza

```bash
docker buildx rm s03-builder
docker image rm s03-report:1 s03-report:2
rm -rf /tmp/s03-cache
```

El cache mount `s03-uv` se queda en tu builder: lo aprovecharás en el proyecto. No borres las imágenes de Python y de uv, que también
se usan allí.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Teoría 06 — Calidad y depuración](../1-teoria/06-calidad-y-depuracion.md) | [Práctica 02 — Secreto de build](02-secreto-de-build.md) |
