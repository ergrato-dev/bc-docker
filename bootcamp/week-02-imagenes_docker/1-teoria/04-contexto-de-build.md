# Contexto de build y .dockerignore

> El punto final de `docker build .` decide qué archivos de tu equipo puede tocar la construcción. Un contexto descuidado hace
> lentos los builds y es la forma más común de publicar un `.env` sin querer.

![La carpeta pasa por el .dockerignore; solo src y los manifiestos llegan al constructor, y .env, .git y node_modules se quedan](../0-assets/03-contexto-y-dockerignore.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Explicar qué es el contexto y quién lo lee
- Decir por qué `COPY ../algo` no funciona
- Escribir un `.dockerignore` de lista de permitidos y otro de exclusiones, y elegir entre los dos
- Medir cuánto se transfiere en un build
- Distinguir lo que hace `.dockerignore` de lo que hace `.gitignore`

## 1. Qué problema resuelve

Tu proyecto ocupa 80 MB: 200 KB de código y el resto en `node_modules`. También tiene un `.env` con credenciales y una carpeta
`.git` con todo el historial. Escribes `COPY . .` porque es corto y funciona.

Acabas de meter en la imagen las dependencias de tu equipo, compiladas para tu sistema, el historial de Git y las credenciales.
Nada avisa: la aplicación arranca. Quien descargue esa imagen puede leerlo todo.

## 2. Cómo funciona

### Quién construye

La CLI no construye. Pide el trabajo a **BuildKit**, el motor de construcción de Docker. BuildKit no ve tu disco: puede estar en
otra máquina. Solo puede pedir archivos de la carpeta que le diste, el **contexto**.

```bash
docker build -t app:1 .              # el contexto es la carpeta actual
docker build -t app:1 -f docker/Dockerfile .   # otro Dockerfile, el mismo contexto
docker build -t app:1 ./api          # el contexto es ./api
```

Dos reglas salen de ahí:

- Las rutas de origen de `COPY` se leen desde la raíz del contexto, no desde el Dockerfile.
- No se puede salir de él. `COPY ../otro/server.js ./` se interpreta como `/otro/server.js` dentro del contexto, y falla:

```
failed to calculate checksum of ref …: "/01-primera/server.js": not found
```

Si necesitas un archivo de la carpeta superior, construye desde arriba y usa `-f`.

### Solo viaja lo que se pide

BuildKit pide los archivos que nombran tus `COPY` y `ADD`, y guarda los que ya recibió para no pedirlos otra vez. Con la misma
carpeta de 80 MB y sin `.dockerignore`:

| Dockerfile | Transferido |
|---|--:|
| `COPY . .` | 83,94 MB |
| `COPY src/ ./src/` | 96 B |

Así que un `COPY` preciso ya evita casi todo el problema. `.dockerignore` es la segunda barrera, y la que protege cuando alguien
escriba `COPY . .` dentro de seis meses.

> 💡 Muchas guías dicen que Docker envía siempre la carpeta completa. Así funcionaba el constructor anterior a BuildKit.

### El archivo .dockerignore

Va en la raíz del contexto. Una regla por línea, y **gana la última que coincida**:

| Regla | Qué excluye |
|---|---|
| `.env` | Ese archivo, solo en la raíz |
| `**/.env` | Todos los `.env`, a cualquier profundidad |
| `.env*` | `.env`, `.env.local`, `.env.production`… en la raíz |
| `**/node_modules` | Todas las carpetas con ese nombre |
| `!README.md` | Lo contrario: vuelve a incluirlo |
| `# texto` | Comentario |

Aquí está la diferencia con `.gitignore`: en Git, `node_modules` coincide a cualquier profundidad. En `.dockerignore`, **solo en la
raíz**. Copiar un archivo al otro sin mirar deja pasar justo lo que querías excluir.

Puedes excluir el propio `Dockerfile` y el `.dockerignore`: BuildKit los lee aparte y el build sigue funcionando.

### Permitir o excluir

**Lista de exclusiones**: entra todo menos lo que nombras.

```
.git
.env*
**/node_modules
```

**Lista de permitidos**: no entra nada menos lo que nombras.

```
*
!package.json
!pnpm-lock.yaml
!src/
```

| | Exclusiones | Permitidos |
|---|---|---|
| Un archivo nuevo en el proyecto | Entra | Se queda fuera |
| Si te olvidas de una regla | Puede filtrarse un secreto, en silencio | El build falla y te lo dice |
| Mantenimiento | Crece con cada herramienta nueva | Cambia solo si cambia lo que se empaqueta |

En una aplicación con una estructura clara, usa la de permitidos: el olvido se nota. La de exclusiones encaja mejor cuando lo que
se empaqueta es casi todo el repositorio.

### El contexto también decide la caché

`COPY . .` depende de **todos** los archivos del contexto. Si el `README.md` está dentro, corregir una coma obliga a repetir esa
capa y las siguientes. Si está excluido, no cuenta. Es el tema del [archivo siguiente](05-capas-y-cache.md).

## 3. Cómo se usa

### Medir lo que se transfiere

```bash
docker build --progress=plain -t s02-ctx:1 . 2>&1 | grep 'transferring context'
# #3 transferring context: 2B done
# #5 transferring context: 83.94MB 0.2s done
```

La primera línea es el propio `.dockerignore`; `2B` significa que no existe. La segunda es tu contexto. En una segunda
construcción verás mucho menos, porque solo viajan los cambios.

### Comprobar qué entró

La única prueba que vale es mirar dentro:

```bash
docker run --rm s02-ctx:4 ls -A
# src
```

En una imagen sin shell ni `ls`, crea un contenedor sin arrancarlo y lista sus archivos:

```bash
docker create --name s02-look s02-ctx:4
docker export s02-look | tar -t | grep '^app/'
docker rm s02-look
```

### Un .dockerignore por Dockerfile

Si un repositorio tiene varios Dockerfile, cada uno puede llevar el suyo. Para `api.Dockerfile`, BuildKit busca primero
`api.Dockerfile.dockerignore`, y si no existe usa `.dockerignore`.

### Un contexto vacío

Cuando el Dockerfile no copia nada, pásalo por la entrada estándar con un guion. No se envía ninguna carpeta:

```bash
docker build -t s02-check:cert - < Dockerfile
```

Verificado con Docker 29.10.2 y buildx 0.39.1, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| `COPY . .` sin `.dockerignore` | Entran `.env`, `.git` y las dependencias de tu equipo | Un `COPY` por carpeta y lista de permitidos |
| Borrar el `.env` con un `RUN rm` | Sigue en la capa anterior | Que no entre |
| Copiar `.gitignore` como `.dockerignore` | `node_modules` solo coincide en la raíz | `**/node_modules` |
| Construir desde tu carpeta personal | Un `COPY . .` se lleva claves y descargas | Una carpeta por proyecto |
| Excluir `pnpm-lock.yaml` o `uv.lock` | El build no puede instalar las versiones exactas | El lock siempre entra |
| Confiar en `.gitignore` para que un secreto no llegue a la imagen | Docker no lo lee | `.dockerignore`, y mirar dentro de la imagen |

## ✅ Checklist de Verificación

- [ ] Sé qué carpeta es el contexto en `docker build -f docker/Dockerfile .`
- [ ] Sé por qué `COPY ../archivo` no funciona
- [ ] Sé cuánto transfiere mi build y dónde leerlo
- [ ] Sé en qué se diferencia `node_modules` en `.gitignore` y en `.dockerignore`
- [ ] Sé qué ocurre con un archivo nuevo en cada tipo de lista
- [ ] Sé comprobar qué archivos acabaron dentro de la imagen

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Arranque, usuario y salud](03-arranque-usuario-y-salud.md) | [Orden de capas y caché](05-capas-y-cache.md) |
