# Práctica 05 — hadolint y build checks

> Heredas un Dockerfile con una docena de defectos. Dos herramientas los señalan en segundos; decidir cuáles importan es cosa tuya.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Leer los avisos de `docker build --check` y de hadolint, y saber qué ve cada uno
- Corregir la causa en lugar de callar el aviso
- Ignorar una regla con una razón escrita
- Hacer que un aviso detenga el build
- Encontrar un fallo con el registro del build y con `--target`

## 📋 Antes de empezar

- [Teoría 06](../1-teoria/06-calidad-y-depuracion.md) leída

---

## Paso 1: El Dockerfile heredado

**Por qué**: trae los defectos que más se ven en proyectos reales. El programa dice qué tipo de archivo es su propio intérprete,
con la herramienta `file` del sistema.

**Comando**:

```bash
mkdir -p ~/s03/05-lint && cd ~/s03/05-lint
cat > app.py <<'EOF'
import os
import subprocess
import sys

kind = subprocess.run(["file", "-bL", sys.executable], capture_output=True, text=True, check=True)
print(os.environ["GREETING"], "-", kind.stdout.split(",")[0])
EOF
cat > Dockerfile <<'EOF'
from python:3.14.11-slim-trixie as build
MAINTAINER equipo@example.com
ARG API_TOKEN
WORKDIR app
RUN apt-get update && apt-get install file
COPY . /app
RUN cd /app && cat app.py | sha256sum > app.sha256

FROM python:3.14.11-slim-trixie AS Final
RUN apt-get update && apt-get install -y file
ENV GREETING hola
COPY --from=build /app /app
CMD python /app/app.py
EOF
cp Dockerfile Dockerfile.old
docker build --progress=plain -t s03-lint:1 . 2>&1 | grep Abort | head -1
# #8 9.054 Do you want to continue? [Y/n] Abort.
```

**Verifica**: tardó unos segundos en fallar, y solo dijo el primer problema. Lee el archivo y apunta los defectos que veas **antes** de
seguir.

---

## Paso 2: Build checks

**Por qué**: vienen con BuildKit y entienden el Dockerfile como lo entiende el constructor. No ejecutan ningún paso.

**Comando**:

```bash
docker build --check . 2>&1 | grep -E '^WARNING|^Check' | cut -d' ' -f1-3
# Check complete, 7
# WARNING: ConsistentInstructionCasing -
# WARNING: MaintainerDeprecated -
# WARNING: SecretsUsedInArgOrEnv -
# WARNING: WorkdirRelativePath -
# WARNING: StageNameCasing -
# WARNING: LegacyKeyValueFormat -
# WARNING: JSONArgsRecommended -
```

**Verifica**: ejecuta `docker build --check .` sin filtrar y mira uno. Cada aviso trae la línea, el motivo y un enlace.

---

## Paso 3: hadolint

**Por qué**: además del Dockerfile, revisa el shell de cada `RUN`. Ve cosas que BuildKit no mira.

**Comando**:

```bash
docker run --rm -i hadolint/hadolint:v2.17.0 hadolint --no-color - < Dockerfile | cut -c1-75
# -:2 DL4000 error: MAINTAINER is deprecated
# -:3 DL3064 warning: Potentially sensitive data should not be used in the `A
# -:4 DL3000 error: Use absolute WORKDIR
# -:5 DL3008 warning: Pin versions in apt get install. Instead of `apt-get in
# -:5 DL3014 warning: Use the `-y` switch to avoid manual input `apt-get -y i
# -:5 DL3015 info: Avoid additional packages by specifying `--no-install-reco
# -:7 DL4006 warning: Set the SHELL option -o pipefail before RUN with a pipe
# -:7 DL3003 warning: Use WORKDIR to switch to a directory
# -:10 DL3008 warning: Pin versions in apt get install. Instead of `apt-get i
# -:10 DL3015 info: Avoid additional packages by specifying `--no-install-rec
# -:10 DL3009 info: Delete the apt lists (/var/lib/apt/lists) after installin
# -:13 DL3025 warning: Use arguments JSON notation for CMD and ENTRYPOINT arg
```

El `-` del principio es el nombre del archivo: hadolint lo leyó de la entrada estándar.

**Verifica**: completa la tabla. ¿Cuál habría avisado del fallo del paso 1?

| Defecto | Build checks | hadolint |
|---|:--:|:--:|
| Token en un `ARG` | | |
| `WORKDIR` relativo | | |
| `apt-get install` sin `-y` | | |
| Tubería sin `pipefail` | | |
| Nombre de etapa con mayúscula | | |

---

## Paso 4: Corregir la causa

**Por qué**: arreglar aviso por aviso deja un Dockerfile sin avisos y mal pensado. Pregunta primero si la línea hace falta: aquí la
primera etapa no compila nada y el token no se usa.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
# check=error=true
FROM python:3.14.11-slim-trixie
# DL3008: Debian retira las versiones viejas de su repositorio; fijarlas rompería el build al primer parche
# hadolint ignore=DL3008
RUN apt-get update \
    && apt-get install -y --no-install-recommends file \
    && rm -rf /var/lib/apt/lists/*
ENV GREETING=hola
WORKDIR /app
COPY app.py ./
RUN sha256sum app.py > app.sha256
USER 10001:10001
CMD ["python", "app.py"]
EOF
docker build -q -t s03-lint:1 . > /dev/null
docker run --rm s03-lint:1
# hola - ELF 64-bit LSB pie executable
```

Entre las dos herramientas eran 19 avisos. Muchos desaparecieron al borrar líneas que sobraban, y el único ignorado lleva su razón al
lado.

**Verifica**:

```bash
docker build --check . 2>&1 | tail -1
# Check complete, no warnings found.
docker run --rm -i hadolint/hadolint:v2.17.0 < Dockerfile; echo "código $?"
# código 0
```

---

## Paso 5: Que el aviso detenga el build

**Por qué**: un aviso que no impide nada acaba siendo paisaje. `# check=error=true`, en la primera línea, convierte los avisos en
errores para todo el que construya.

**Comando**: estropea el `CMD`.

```bash
sed 's/^CMD.*/CMD python app.py/' Dockerfile > Dockerfile.bad
docker build -f Dockerfile.bad . 2>&1 | tail -1
# ERROR: failed to build: failed to solve: lint violation found for rules: JSONArgsRecommended
```

**Verifica**: quita la primera línea y verás el mismo aviso con el build terminado.

```bash
sed '1d' Dockerfile.bad > Dockerfile.warn
docker build -q -f Dockerfile.warn -t s03-lint:warn . > /dev/null 2>&1; echo "código $?"
# código 0
```

---

## Paso 6: Un fallo que ningún linter ve

**Por qué**: los linters revisan cómo está escrito, no si funciona. Para eso quedan el registro del build y mirar la etapa por dentro.

**Comando**:

```bash
sed 's/^FROM.*/& AS base/; s/^RUN sha256sum.*/FROM base AS sum\nRUN sha256sum aap.py > app.sha256/' Dockerfile > Dockerfile.err
docker build --check -f Dockerfile.err . 2>&1 | tail -1
# Check complete, no warnings found.
docker build -q -t s03-lint:err -f Dockerfile.err . > /dev/null 2>&1; echo "código $?"
# código 1
```

Aunque lo lanzaste callado, BuildKit guardó la salida:

```bash
docker buildx history logs 2>&1 | grep -m1 'No such file'
# #9 0.202 sha256sum: aap.py: No such file or directory
```

**Verifica**: construye hasta la etapa anterior al fallo y entra a mirar.

```bash
docker build -q -f Dockerfile.err --target base -t s03-lint:debug . > /dev/null
docker run --rm s03-lint:debug ls /app
# app.py
```

El archivo se llama `app.py`. Error encontrado.

---

## ✅ Resultado

- [ ] Sabes qué revisa cada herramienta y tienes un ejemplo de algo que solo ve una
- [ ] Tu Dockerfile pasa las dos, y sabes defender la regla ignorada
- [ ] Un aviso detiene tu build
- [ ] Recuperaste la salida de un build que ya había terminado
- [ ] Usaste `--target` para mirar justo antes del fallo

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `# check=error=true` no hace nada | No está en la primera línea, o hay algo antes | Las directivas van antes que cualquier otra línea |
| hadolint sigue avisando de DL3008 | El comentario `ignore` no está justo encima del `RUN` | Muévelo a la línea anterior |
| hadolint no imprime nada y no termina | Falta `-i` o `< Dockerfile` | Lee de la entrada estándar: necesita los dos |
| `history logs` enseña otro build | Hubo uno después | `docker buildx history ls` y pasa el identificador |

## 🧹 Limpieza

```bash
docker image rm s03-lint:1 s03-lint:warn s03-lint:debug
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 04 — Bake con dos imágenes](04-bake-dos-imagenes.md) | [Proyecto — Dos servicios con bake](../3-proyecto/README.md) |
