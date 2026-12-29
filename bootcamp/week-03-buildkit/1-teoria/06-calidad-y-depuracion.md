# Calidad y depuración

> Un Dockerfile puede construir hoy y estar mal: frágil, lento o con una clave a la vista. Los linters lo dicen en segundos. Cuando aun
> así falla, hay formas de mirar dentro del build sin adivinar.

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Revisar un Dockerfile con `docker build --check` y con hadolint
- Decir qué ve cada uno y qué no ve ninguno
- Conseguir que un aviso detenga el build
- Ignorar una regla dejando escrita la razón
- Depurar un build fallido con el registro, `--target` y `--no-cache-filter`

## 1. Qué problema resuelve

Los errores de un Dockerfile se descubren tarde. Unos, tras varios minutos de build. Otros, en producción: el contenedor que tarda diez
segundos en parar porque su `CMD` está en forma shell. Muchos son siempre los mismos y se detectan leyendo el archivo.

En la semana 02 ejecutaste las dos herramientas sin detenerte en ellas. Aquí decides qué hacer con lo que dicen.

## 2. Cómo funciona

### Build checks

Vienen dentro de BuildKit. `--check` los ejecuta sin construir:

```bash
docker build --check .
```

```
WARNING: WorkdirRelativePath - https://docs.docker.com/go/dockerfile/rule/workdir-relative-path/
Relative workdir "app" can have unexpected results if the base image changes
Dockerfile:4
--------------------
   2 |     ARG API_TOKEN
   3 |     MAINTAINER equipo@example.com
   4 | >>> WORKDIR app
```

Termina con código 1 si hay avisos, y eso basta para usarlo en un script. En un build normal también se evalúan, pero solo informan.

Las reglas que más vas a encontrar:

| Regla | Qué detecta |
|---|---|
| `SecretsUsedInArgOrEnv` | Un `ARG` o `ENV` con nombre de secreto |
| `JSONArgsRecommended` | `CMD` o `ENTRYPOINT` en forma shell |
| `WorkdirRelativePath` | `WORKDIR` sin ruta absoluta |
| `UndefinedVar` | Una variable sin declarar en un `COPY` o un `ENV`: suele ser una errata |
| `LegacyKeyValueFormat` | `ENV CLAVE valor`, sin el signo igual |
| `StageNameCasing` | Nombres de etapa con mayúsculas |

`SecretsUsedInArgOrEnv` mira el **nombre**, no el valor. `ARG API_TOKEN` avisa; `ARG X` con una contraseña dentro, no.

### hadolint

Es un proyecto aparte. Revisa el Dockerfile y además analiza el shell de cada `RUN` con ShellCheck.

```bash
docker run --rm -i hadolint/hadolint:v2.17.0 < Dockerfile
# -:5 DL3014 warning: Use the `-y` switch to avoid manual input `apt-get -y install <package>`
# -:7 DL4006 warning: Set the SHELL option -o pipefail before RUN with a pipe in it. …
```

Los códigos `DL` son de hadolint; los `SC`, de ShellCheck. Cada uno tiene una página que explica el motivo.

### Quién ve qué

Sobre el Dockerfile de la [práctica 05](../2-practicas/05-hadolint-y-build-checks.md):

| Defecto | Build checks | hadolint |
|---|:--:|:--:|
| Token en un `ARG` | ✅ | ✅ |
| `WORKDIR` relativo | ✅ | ✅ |
| `CMD` en forma shell | ✅ | ✅ |
| Etapa con mayúsculas | ✅ | |
| `apt-get install` sin `-y` | | ✅ |
| Tubería sin `pipefail` | | ✅ |
| Copiar un archivo que no existe | | |
| El programa no arranca | | |

Se solapan y se complementan: pasa las dos. La última parte de la tabla recuerda el límite. Un linter revisa cómo está escrito el
Dockerfile, no lo que hace.

### Una tubería que miente

DL4006 merece explicación, porque es un fallo silencioso:

```dockerfile
RUN curl -f https://example.com/datos.csv | sort > datos.csv
```

El código de salida de una tubería es el del **último** comando. Si `curl` falla, `sort` ordena la nada, termina con 0 y el build sigue
con un archivo vacío. Con `pipefail` falla la tubería entera:

```dockerfile
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
```

O quita la tubería: descarga en un comando y procesa en otro, unidos con `&&`.

## 3. Cómo se usa

### Que un aviso detenga el build

En la primera línea del Dockerfile:

```dockerfile
# check=error=true
```

```
ERROR: failed to build: failed to solve: lint violation found for rules: JSONArgsRecommended
```

Es una **directiva**: parece un comentario, pero BuildKit la lee. Va antes que cualquier otra línea. Con ella la regla viaja con el
archivo y se aplica a quien construya, sin configurar nada.

### Ignorar una regla

A veces la regla no encaja. Se ignora esa, en ese sitio y con el motivo:

```dockerfile
# DL3008: Debian retira las versiones viejas de su repositorio; fijarlas rompería el build al primer parche
# hadolint ignore=DL3008
RUN apt-get update && apt-get install -y --no-install-recommends file \
    && rm -rf /var/lib/apt/lists/*
```

El comentario va justo encima de la instrucción. Para los build checks, en la directiva: `# check=skip=JSONArgsRecommended;error=true`.

Para todo un repositorio, hadolint lee `.hadolint.yaml`:

```yaml
ignored:
  - DL3008
failure-threshold: warning
```

```bash
docker run --rm -i -v "$PWD/.hadolint.yaml:/.config/hadolint.yaml:ro" \
  hadolint/hadolint:v2.17.0 < Dockerfile
```

Una excepción sin explicación la borrará alguien, o peor, la copiará.

### Depurar: de lo barato a lo caro

**1. Lee la salida completa.** La vista por defecto recorta. `--progress=plain` la enseña entera.

**2. Recupera un build que ya pasó.** Aunque lo lanzaras callado:

```bash
docker buildx history ls | head -3
docker buildx history logs
# #9 [sum 1/1] RUN sha256sum aap.py > app.sha256
# #9 0.202 sha256sum: aap.py: No such file or directory
```

**3. Párate antes del fallo.** Construye la etapa anterior y entra:

```bash
docker build --target base -t debug .
docker run --rm -it debug sh
```

Si el fallo está en mitad de una etapa, pon un `FROM base AS siguiente` antes de la línea que falla. No cambia el resultado y te da un
punto donde parar.

**4. Repite solo una etapa.** Cuando sospechas de la caché:

```bash
docker build --no-cache-filter build -t app:1 .
```

La etapa que copia de ella puede seguir saliendo de la caché. Si quieres ver el cambio en la imagen, nombra las dos: `build,runtime`.

**5. Pregunta qué admite un Dockerfile ajeno**, sin leerlo entero:

```bash
docker build --call=targets .
# TARGET          DESCRIPTION
# build
# final (default)
docker build --call=outline .
# TARGET: final
#
# BUILD ARG   VALUE   DESCRIPTION
# API_TOKEN
```

buildx incluye además un depurador que abre un shell en el paso que falla, `docker buildx debug build`. En la 0.39 sigue siendo
**experimental**: hay que activarlo con `BUILDX_EXPERIMENTAL=1` y puede cambiar. Los cinco pasos de arriba no dependen de él.

### Un mensaje, un culpable

| Mensaje | Dónde mirar |
|---|---|
| `"/x": not found` en un `COPY` | El contexto y `.dockerignore` |
| `exit code: 127` | El programa no está en la imagen, o no en el `PATH` |
| `exit code: 126` | Está y no se puede ejecutar: permisos o arquitectura |
| `exec format error` | Arquitectura: [teoría 04](04-multiplataforma.md) |
| `secret x: not found` | Falta `--secret`, o el `id` no coincide |
| `lint violation found` | Un aviso con `error=true` |

Verificado con Docker 29.10.2, buildx 0.39.1 y hadolint 2.17.0, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Avisos que se leen y no detienen nada | En un mes hay cuarenta y nadie mira | `# check=error=true` |
| Ignorar una regla para todo el repositorio | Tapa también los casos en que tenía razón | Ignorar en la línea, con motivo |
| Corregir el aviso sin preguntar si la línea hace falta | Dejas código inútil bien escrito | Borrar primero |
| Depurar cambiando cosas al azar | Cada intento cuesta un build | `--target` y un shell |
| `--no-cache` para ver si se arregla | Tarda más y no explica nada | `--no-cache-filter` de la etapa sospechosa |
| Fiarse de que pasa el lint | No dice si funciona | Ejecutar la imagen |

## ✅ Checklist de Verificación

- [ ] Sé qué revisa hadolint que BuildKit no
- [ ] Sé por qué una tubería puede ocultar un fallo
- [ ] Sé dónde va `# check=error=true` y a quién afecta
- [ ] Sé ignorar una regla en una línea, con su razón
- [ ] Sé leer la salida de un build que terminó hace un rato
- [ ] Sé quedarme en el paso anterior al fallo

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Bake](05-bake.md) | [Práctica 01 — Cache mount con uv](../2-practicas/01-cache-mount-con-uv.md) |
