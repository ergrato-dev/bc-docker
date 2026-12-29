# Orden de capas y caché

> El mismo Dockerfile, con dos líneas cambiadas de sitio, tarda seis segundos o uno. La caché no se configura: se aprovecha
> ordenando las instrucciones de lo que menos cambia a lo que más.

![Con el código antes de instalar, un cambio repite la instalación; con los manifiestos primero, solo se repite la copia del código](../0-assets/04-orden-y-cache.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Decir cuándo se reutiliza cada tipo de instrucción
- Predecir qué pasos se repetirán tras un cambio concreto
- Ordenar un Dockerfile para que cambiar el código no reinstale las dependencias
- Explicar para qué sirve el archivo de lock dentro de una imagen
- Reconocer cuándo la caché te está dando algo viejo

## 1. Qué problema resuelve

Construyes la imagen veinte veces al día. Casi siempre cambiaste una línea de código, pero cada build descarga otra vez las mismas
dependencias. Son segundos en un ejercicio y minutos en un proyecto real, multiplicados por cada persona del equipo y por cada
ejecución de la integración continua.

BuildKit ya guarda el resultado de cada paso. Si los repite es porque el orden del Dockerfile le dice que ya no valen.

## 2. Cómo funciona

### Las dos reglas

1. Un paso se reutiliza si **su instrucción y sus entradas** son las mismas.
2. Cuando un paso se repite, **se repiten todos los que dependen de él**.

La segunda es la que cuesta tiempo. Cada paso se construye sobre los archivos del anterior: si el tercero cambia, el cuarto
parte de otra cosa y su resultado guardado no sirve.

### Qué son las entradas de cada instrucción

| Instrucción | Se repite cuando cambia… | No la afecta |
|---|---|---|
| `FROM` | El digest de la imagen base | |
| `COPY`, `ADD` | El contenido de los archivos copiados, su ruta o sus permisos | La fecha de modificación |
| `RUN` | El texto del comando, o un `ARG` o `ENV` declarado antes | Lo que haya en internet |

Se puede ver con un Dockerfile de cuatro líneas:

```dockerfile
FROM alpine:3.25.1
ARG V=1
COPY a.txt /
RUN date > /fecha
```

| Qué haces | `COPY` | `RUN` |
|---|:--:|:--:|
| `touch a.txt`: cambia la fecha, no el contenido | `CACHED` | `CACHED` |
| Esperar una hora y repetir | `CACHED` | `CACHED` |
| `--build-arg V=2` | `CACHED` | Se repite |
| Añadir una línea a `a.txt` | Se repite | Se repite |

Fíjate en dos filas:

- **La segunda**: `/fecha` guarda la hora del primer build. `RUN` no sabe que el comando daría otro resultado. Con
  `apt-get update` pasa igual: la lista de paquetes puede tener semanas.
- **La tercera**: el `RUN` no usa `V`, y aun así se repite. Un `ARG` es una variable disponible en los `RUN` siguientes, y BuildKit
  no intenta adivinar si la lees. Declara cada `ARG` lo más abajo que puedas, sobre todo si cambia en cada build, como una versión.

### De lo estable a lo cambiante

| Orden | Qué va ahí | Cada cuánto cambia |
|:--:|---|---|
| 1 | Imagen base | Meses |
| 2 | Paquetes del sistema | Meses |
| 3 | Manifiesto y lock: `package.json` y `pnpm-lock.yaml`, `pyproject.toml` y `uv.lock` | Semanas |
| 4 | Instalación de dependencias | Semanas |
| 5 | Tu código | Varias veces al día |
| 6 | Versión, etiquetas y `CMD` | No crean capas con archivos |

La clave está en separar los pasos 3 y 5. `COPY . .` antes de instalar mezcla lo que cambia cada semana con lo que cambia cada
minuto.

Mal ordenado, cualquier cambio en el código repite la instalación:

```dockerfile
COPY . .
RUN uv sync --locked
```

Bien ordenado:

```dockerfile
COPY pyproject.toml uv.lock ./
RUN uv sync --locked
COPY app/ ./app/
```

Medido en la [práctica 05](../2-practicas/05-optimizar-python-con-uv.md), tras cambiar una línea del código:

| Orden | Reconstruir |
|---|--:|
| Todo antes de instalar | 6,0 s |
| Manifiesto y lock primero | 1,0 s |

Con 21 paquetes la diferencia son cinco segundos. Crece con el número de dependencias.

### El lock es parte de la receta

El manifiesto dice qué quieres; el lock, qué versión exacta de cada paquete, incluidas las dependencias de tus dependencias, con
su hash. Sin él, el mismo Dockerfile instala cosas distintas según el día.

| Gestor | Comando en el Dockerfile | Si el lock no coincide con el manifiesto |
|---|---|---|
| pnpm | `pnpm install --frozen-lockfile` | Falla |
| uv | `uv sync --locked` | Falla |

Que falle es lo que quieres. Este es el mensaje de uv:

```
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
hint: To update the lockfile, run `uv lock`.
```

El lock se actualiza en tu equipo, se revisa y se guarda en Git. El build solo lo obedece.

### Lo que queda para la semana 03

La caché de esta semana es por capas: si cambia el lock, se descarga todo otra vez, aunque hayas añadido un solo paquete. BuildKit
ofrece montajes de caché que conservan las descargas, y puede guardar la caché en un registro para compartirla. Ahí continúa la
semana 03.

## 3. Cómo se usa

### Ver qué se reutilizó

```bash
docker build --progress=plain -t s02-uv:4 . 2>&1 | grep -E '\] (COPY|RUN)|CACHED'
```

Busca el primer paso sin `CACHED`: ese es el que cambió. Los de debajo se repiten por arrastre. Los pasos pueden aparecer
desordenados, porque BuildKit ejecuta a la vez los que no dependen entre sí. Guíate por la numeración `[2/5]`.

### Ignorar la caché a propósito

```bash
docker build --no-cache -t app:1 .        # repite todos los pasos
docker build --pull -t app:1 .            # pregunta al registro si la imagen base cambió
```

`--pull` importa más de lo que parece: una etiqueta como `node:24.24.0-alpine` puede reconstruirse con parches del sistema, y sin
esta opción sigues usando la copia que ya tenías. Un build de publicación debería llevarla.

### Lo que ocupa la caché

```bash
docker buildx du | tail -4
# (cifras de tu equipo: reutilizable, compartida, privada y total)
```

Es una caché: se puede recuperar, pagando con un build lento. BuildKit la limpia solo cuando crece demasiado.

Verificado con Docker 29.10.2 y buildx 0.39.1, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| `COPY . .` antes de instalar | Cada cambio de código reinstala todo | Manifiesto y lock, instalar, código |
| `ARG` con la versión al principio | Invalida todos los `RUN` de debajo | Declararlo justo antes de usarlo |
| Un `RUN` por cada paquete del sistema | Más capas y ninguna ventaja | Un `RUN` con la lista |
| `--no-cache` por costumbre | Pagas el build completo siempre | `--pull` para la base; `--no-cache` ante una sospecha concreta |
| Instalar sin lock | Dos builds del mismo commit dan imágenes distintas | `--frozen-lockfile` o `--locked` |
| Confiar en que `RUN` trae lo último | Reutiliza el resultado de hace semanas | Versiones fijadas y cambios explícitos |

## ✅ Checklist de Verificación

- [ ] Sé qué cambia la caché de un `COPY` y qué no
- [ ] Sé por qué un `RUN date` puede devolver una hora vieja
- [ ] Sé por qué un `ARG` que nadie usa puede repetir un `RUN`
- [ ] Sé ordenar manifiesto, instalación y código
- [ ] Sé qué hacen `--frozen-lockfile` y `--locked` cuando el lock está desactualizado
- [ ] Sé localizar en la salida el paso que rompió la caché
- [ ] Sé qué diferencia hay entre `--pull` y `--no-cache`

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Contexto de build y .dockerignore](04-contexto-de-build.md) | [Multi-stage e imagen base](06-multi-stage-e-imagen-base.md) |
