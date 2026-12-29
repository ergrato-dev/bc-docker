# Dockerfile básico

> Un Dockerfile es una receta: cada línea dice cómo pasar de una imagen a la siguiente. Con seis instrucciones ya puedes
> empaquetar una aplicación y que otra persona la reconstruya igual.

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Leer un Dockerfile y decir qué ocurre al construir y qué ocurre al arrancar
- Escribir uno con `FROM`, `WORKDIR`, `COPY`, `RUN`, `EXPOSE` y `CMD`
- Explicar por qué `RUN cd` no hace lo que parece
- Diferenciar `EXPOSE` de publicar un puerto
- Interpretar la salida de `docker build` y localizar la línea que falla

## 1. Qué problema resuelve

La semana pasada usaste imágenes de otros. Tu aplicación no está en ninguna. Podrías arrancar un contenedor de Node, copiar
dentro tus archivos y guardar el resultado, pero nadie sabría qué hiciste, y al salir una versión de Node con un parche de
seguridad tendrías que repetirlo de memoria.

El Dockerfile convierte esos pasos en un archivo de texto. Se guarda en Git, se revisa como el código y se ejecuta en
cualquier equipo.

## 2. Cómo funciona

### Construir y arrancar son dos momentos

Es la distinción más importante de la semana:

| Momento | Comando | Instrucciones que actúan |
|---|---|---|
| **Construcción** | `docker build` | `FROM`, `WORKDIR`, `COPY`, `RUN` |
| **Arranque** | `docker run` | `CMD`, `ENTRYPOINT`, `HEALTHCHECK` |

`RUN` se ejecuta al construir y su resultado queda grabado. `CMD` no se ejecuta al construir: se anota en la configuración y se
lanza cada vez que arranca un contenedor.

De ahí sale un error clásico: arrancar la base de datos con `RUN`. El proceso muere al terminar el paso, porque una capa guarda
archivos, no procesos.

### Las seis instrucciones

```dockerfile
FROM node:24.24.0-alpine
WORKDIR /app
COPY package.json server.js ./
RUN node --check server.js
EXPOSE 3000
CMD ["node", "server.js"]
```

**`FROM`** elige la imagen de partida, con versión exacta. Heredas sus archivos y también su configuración: variables,
usuario, `ENTRYPOINT` y `CMD`.

**`WORKDIR`** fija la carpeta de trabajo para las instrucciones siguientes y para el contenedor. Si no existe, la crea. Usa
una ruta absoluta.

**`COPY origen destino`** trae archivos del **contexto**, la carpeta que pasas a `docker build`. Un destino acabado en `/` es una
carpeta; con varios orígenes es obligatorio. Copiar una carpeta copia **su contenido**, no la carpeta:

| Escribes | Resultado en `/app` |
|---|---|
| `COPY src ./` | `/app/index.js` |
| `COPY src ./src` | `/app/src/index.js` |

**`RUN`** ejecuta un comando dentro de la imagen y guarda lo que cambió en los archivos.

**`EXPOSE`** anota en qué puerto escucha la aplicación. **No abre ni publica nada**: es documentación que leen las personas y
algunas herramientas. Para llegar desde tu equipo sigues necesitando `-p`.

**`CMD`** es el programa por defecto. Solo cuenta el último, y lo que escribas después del nombre de la imagen en `docker run` lo
reemplaza.

### Cada RUN empieza de cero

Cada `RUN` arranca un proceso nuevo sobre los archivos del paso anterior. Los archivos se conservan; el estado del shell, no:

```dockerfile
FROM alpine:3.25.1
RUN cd /tmp
RUN pwd
WORKDIR /srv
RUN pwd
```

El primer `pwd` escribe `/` y el segundo `/srv`. El `cd` murió con su shell. Lo mismo pasa con `export`: para una variable que
dure usa `ENV`.

### COPY o ADD

`ADD` hace lo mismo que `COPY` y dos cosas más: descomprime los tar locales y descarga desde una URL. Usa `COPY` salvo que
necesites una de las dos: quien lea tu Dockerfile sabrá que no hay sorpresas. Si descargas con `ADD`, exige el hash. Con
`--checksum`, el build falla si el servidor entrega otra cosa:

```dockerfile
ADD --checksum=sha256:<hash> https://example.com/tool.tar.gz /tmp/
```

### Instalar paquetes del sistema

En Debian y Ubuntu, la lista de paquetes se descarga, se usa y se borra en el mismo `RUN`:

```dockerfile
RUN apt-get update \
  && apt-get install -y --no-install-recommends curl \
  && rm -rf /var/lib/apt/lists/*
```

Dejar `apt-get update` en su propia línea trae un problema: la caché guarda esa lista, y semanas después la instalación pide
versiones que el servidor ya no tiene. En Alpine basta `apk add --no-cache curl`.

## 3. Cómo se usa

### Construir

```bash
docker build -t s02-hola:1 .
```

- `-t` pone nombre y versión. Sin él obtienes una imagen que solo puedes nombrar por su ID.
- El punto es el **contexto**, no la ubicación del Dockerfile. El Dockerfile se busca dentro de él, y con `-f` eliges otro.

### Leer la salida

La salida normal se va reescribiendo en la terminal. Con `--progress=plain` queda completa, y es la que se pega en un informe:

```bash
docker build --progress=plain -t s02-hola:2 .
# ...
# #6 [2/3] WORKDIR /app
# #6 CACHED
#
# #7 [3/3] COPY package.json server.js ./
# #7 DONE 0.0s
# ...
```

- `[2/3]` es el paso 2 de 3. Solo se numeran los que producen archivos.
- `CACHED` indica que reutilizó un resultado anterior.
- Las líneas `[internal]` son preparativos: leer el Dockerfile, el `.dockerignore` y el contexto.

### Leer un error

```
Dockerfile:3
--------------------
   1 |     FROM node:24.24.0-alpine
   2 |     WORKDIR /app
   3 | >>> COPY package.json servidor.js ./
   4 |     EXPOSE 3000
   5 |     CMD ["node", "server.js"]
--------------------
ERROR: failed to build: failed to solve: failed to compute cache key: failed to calculate
checksum of ref …: "/servidor.js": not found
```

Las flechas `>>>` marcan la línea. En el mensaje, igual que la semana pasada, lee el final: `/servidor.js` no está en el
contexto. La barra inicial es la raíz del contexto, no la de tu disco.

### Revisar sin construir

```bash
docker build --check .
# ...
# Check complete, no warnings found.
```

BuildKit comprueba el Dockerfile y avisa de errores frecuentes. **hadolint** es un linter aparte, con más reglas:

```bash
docker run --rm -i hadolint/hadolint:v2.17.0 < Dockerfile
# (sin salida: no encontró nada)
```

### Anotar qué es la imagen

`LABEL` guarda metadatos. Usa los nombres del estándar OCI, que las herramientas ya reconocen:

```dockerfile
LABEL org.opencontainers.image.title="biblioteca-api" \
      org.opencontainers.image.version="1.0.0"
```

Verificado con Docker 29.10.2 y buildx 0.39.1, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| ❌ `FROM node:latest` o `FROM node` | El build de mañana usa otra versión sin avisar | `FROM node:24.24.0-alpine` |
| `RUN cd /app` | No afecta a la línea siguiente | `WORKDIR /app` |
| `RUN apt-get update` en su propia línea | La caché conserva una lista vieja | `update` e `install` en el mismo `RUN` |
| Creer que `EXPOSE` publica el puerto | La web no responde y no hay ningún error | `-p 127.0.0.1:3000:3000` al arrancar |
| `RUN node server.js` | El build se queda esperando a que el servidor termine | `CMD ["node", "server.js"]` |
| `ADD` para copiar archivos locales | Descomprime un tar sin que lo pidas | `COPY` |

## ✅ Checklist de Verificación

- [ ] Sé qué instrucciones actúan al construir y cuáles al arrancar
- [ ] Sé por qué un `cd` en un `RUN` no llega al siguiente
- [ ] Sé qué diferencia hay entre `COPY src ./` y `COPY src ./src`
- [ ] Sé qué hace y qué no hace `EXPOSE`
- [ ] Sé qué significa el punto final de `docker build -t app:1 .`
- [ ] Sé encontrar en un error de build la línea y la causa

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Anatomía de una imagen](01-anatomia-imagen.md) | [Arranque, usuario y salud](03-arranque-usuario-y-salud.md) |
