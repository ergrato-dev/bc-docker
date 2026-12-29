# Bake

> Los argumentos de un `docker build` real no caben en la memoria de nadie: plataformas, etiquetas, secretos, caché. Bake los escribe en
> un archivo que se revisa, se versiona y construye varias imágenes a la vez.

![Bake lee targets, grupos y variables de un archivo y lanza todos los builds juntos](../0-assets/05-bake.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Pasar un `docker build` con opciones a un `target`
- Construir varias imágenes con un `group`
- Usar variables, validarlas y cambiarlas desde fuera
- Quitar repetición con `inherits` y `matrix`
- Usar el resultado de un target como base de otro
- Revisar lo que se va a construir antes de hacerlo

## 1. Qué problema resuelve

Con lo de esta semana, construir una imagen se parece a esto:

```bash
docker build --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.0.0 \
  --secret id=seal_key,src=seal_key.txt \
  --cache-from type=local,src=.buildcache/api --cache-to type=local,dest=.buildcache/api,mode=max \
  -t s03-api:1.0.0 ./api
```

Y hay una por imagen. Acaba en un README desactualizado o en un script de shell con bucles y comillas. Los dos construyen las imágenes
en fila y ninguno te dice qué va a hacer.

## 2. Cómo funciona

### Target

Un `target` es un `docker build` con nombre. Casi cada opción tiene su campo:

| Opción | Campo |
|---|---|
| El punto final | `context` |
| `-f` | `dockerfile`, relativo al contexto |
| `--target` | `target` |
| `-t` | `tags` |
| `--build-arg` | `args` |
| `--platform` | `platforms` |
| `--secret` | `secret` |
| `--cache-from`, `--cache-to` | `cache-from`, `cache-to` |
| `--output` | `output` |

```hcl
target "api" {
  context   = "./api"
  tags      = ["s03-api:1.0.0"]
  args      = { APP_VERSION = "1.0.0" }
  platforms = ["linux/amd64", "linux/arm64"]
}
```

El archivo se llama `docker-bake.hcl` y está en HCL, un lenguaje de configuración: bloques con nombre y pares `campo = valor`. Va en la
raíz del repositorio.

### Group

```hcl
group "default" {
  targets = ["api", "probe"]
}
```

`docker buildx bake` construye `default`. `docker buildx bake api`, solo ese target. BuildKit recibe todo junto: si dos targets tienen un
paso idéntico, lo hace una vez, y lo que no depende entre sí va en paralelo.

### Variables

```hcl
variable "VERSION" {
  default = "1.0.0"
  validation {
    condition     = can(regex("^[0-9]+[.][0-9]+[.][0-9]+$", VERSION))
    error_message = "VERSION debe tener la forma 1.2.3."
  }
}

target "api" {
  tags = ["s03-api:${VERSION}"]
  args = { APP_VERSION = VERSION }
}
```

Sola se escribe `VERSION`; dentro de un texto, `"${VERSION}"`. Una variable de entorno con el mismo nombre gana al valor por defecto:

```bash
VERSION=1.1.0 docker buildx bake
VERSION=v1 docker buildx bake
# ERROR: docker-bake.hcl:4,21-70: Validation failed; VERSION debe tener la forma 1.2.3.
```

Una variable de bake y un `ARG` del Dockerfile son cosas distintas. La primera vive en el archivo de bake; llega al Dockerfile solo si la
pones en `args`.

### Herencia

```hcl
target "_common" {
  platforms = ["linux/amd64", "linux/arm64"]
  args      = { APP_VERSION = VERSION }
}

target "api" {
  inherits = ["_common"]
  context  = "./api"
}
```

`api` recibe los campos de `_common` y puede reemplazarlos. El guion bajo es solo una costumbre para decir «no me construyas
directamente».

### Matrix

Cuando los targets solo se diferencian en un valor:

```hcl
target "app" {
  name     = cmd
  inherits = ["_common"]
  matrix   = { cmd = ["greeter", "clock"] }
  args     = { CMD_NAME = cmd }
  tags     = ["s03-${cmd}:${VERSION}"]
}
```

Bake genera un target por valor, `greeter` y `clock`, y un grupo `app` con los dos. `name` es obligatorio: sin él, los targets
generados se llamarían igual. Con dos listas en `matrix` salen todas las combinaciones.

No uses `matrix` para las plataformas. `platforms` da una etiqueta con un índice; `matrix` daría dos imágenes sueltas.

### Un target como base de otro

```hcl
target "base" {
  context    = "."
  dockerfile = "base.Dockerfile"
}

target "app" {
  context    = "."
  dockerfile = "app.Dockerfile"
  contexts   = { base = "target:base" }
  tags       = ["app:1"]
}
```

En `app.Dockerfile`, `FROM base` usa el resultado del primer target. Bake los ordena solo y no hace falta publicar la base en ningún
registro. Sirve para la imagen común de un equipo; si solo la usa un Dockerfile, una etapa es más simple.

## 3. Cómo se usa

### Mirar antes de construir

```bash
docker buildx bake --print
```

Escribe en JSON lo que pediría, con variables, herencia y `matrix` ya resueltas. No construye nada. Es la primera respuesta a «¿por qué
no coge mi variable?».

```bash
docker buildx bake --list=targets
docker buildx bake --list=variables
docker buildx bake --check          # las comprobaciones de la teoría 06, en todos los targets
```

### Cambiar algo puntual

```bash
docker buildx bake --set '*.platform=linux/amd64'      # todos los targets, solo tu arquitectura
docker buildx bake --set 'api.args.APP_VERSION=dev'    # un argumento de uno
```

`--set` gana a todo lo demás. Las comillas evitan que el shell interprete el asterisco. Si repites el mismo `--set` cada día, le falta
una variable al archivo.

### Secretos

```hcl
target "api" {
  context = "./api"
  secret  = ["id=seal_key,src=seal_key.txt"]
}
```

El archivo de bake lleva la **ruta**, nunca el valor. Si el archivo no existe, bake se detiene antes de construir:

```
ERROR: failed to stat seal_key.txt: stat seal_key.txt: no such file or directory
```

No pongas un secreto en una `variable`: acabaría en `args`, y `--print` lo enseñaría.

### Rutas fuera del proyecto

Un archivo de bake ajeno podría leer cualquier fichero tuyo. Por eso bake pide permiso para lo que esté fuera de la carpeta:

```
 - Read access to path /tmp/s03-k

Pass "--allow=fs.read=/tmp/s03-k" to grant requested privileges.
```

En una terminal pregunta; en un servidor de integración, falla. Lee lo que pide antes de concederlo.

### Bake y Compose

| | Bake | Compose |
|---|---|---|
| Describe | Cómo se **construyen** las imágenes | Cómo se **ejecutan** los contenedores |
| Resultado | Imágenes | Servicios en marcha |

Bake también lee un `compose.yaml` que encuentre en la carpeta y toma de él las secciones `build`. Compose empieza en la semana 07.

Verificado con Docker 29.10.2 y buildx 0.39.1, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| La versión escrita en cada target | Al subirla se olvida una | Una `variable` |
| Un secreto en `variable` o en `args` | Sale en `--print` y en el registro del build | `secret` con la ruta |
| `matrix` con las arquitecturas | Imágenes sueltas en lugar de un índice | `platforms` |
| Un script que llama a `docker build` en bucle | En fila y sin compartir pasos | Un `group` |
| Tres niveles de `inherits` | Nadie sabe de dónde sale un valor | Un `_common` y nada más |
| Bake para una imagen con dos opciones | Un archivo más que mantener | `docker build` |

## ✅ Checklist de Verificación

- [ ] Sé pasar una opción de `docker build` a su campo en un target
- [ ] Sé qué construye `docker buildx bake` sin argumentos
- [ ] Sé quién gana entre valor por defecto, variable de entorno y `--set`
- [ ] Sé qué diferencia hay entre una `variable` y un `ARG`
- [ ] Sé cuándo usar `matrix` y cuándo `platforms`
- [ ] Sé ver lo que se construirá sin construirlo

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Multiplataforma](04-multiplataforma.md) | [Calidad y depuración](06-calidad-y-depuracion.md) |
