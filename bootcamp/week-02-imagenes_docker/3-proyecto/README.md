# Proyecto — API optimizada y sin root

> Recibes una API que funciona. La conviertes en una imagen que alguien se atrevería a poner en producción: pequeña, sin root, que
> dice si está sana y que sabe terminar.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 🎯 Objetivo

Escribir el `Dockerfile` y el `.dockerignore` de una API REST en Node con pnpm, adaptarla a tu dominio y demostrar con comandos que
cumple cada requisito. **Tiempo estimado**: 2,5 h.

## 📦 Qué construyes

Una API con Express que guarda sus datos en memoria:

| Ruta | Respuesta |
|---|---|
| `GET /` | Nombre y versión |
| `GET /health` | `{"status":"ok"}` |
| `GET /books` | Todos los registros |
| `GET /books/:id` | Uno, o 404 |
| `POST /books` | Crea uno y responde 201, o 400 si falta el título |

`books` es el ejemplo de una biblioteca de barrio. El tuyo depende de tu dominio.

El punto de partida está en `starter/`, con diez `TODO` numerados. La API ya funciona; lo que falta es la imagen:

```
starter/
├── package.json        versiones exactas; no necesitas cambiarlo
├── pnpm-lock.yaml      generado; no se edita a mano
├── .dockerignore       TODO 1
├── Dockerfile          TODO 2 a 8
└── src/index.js        TODO 9 y 10
```

### Cómo traer pnpm

La imagen de Node no incluye pnpm. Se copia desde su imagen oficial, con versión exacta, y se enlaza para que esté en el `PATH`:

```dockerfile
COPY --from=ghcr.io/pnpm/pnpm:12.30.1-alpine /opt/pnpm /opt/pnpm
RUN ln -s /opt/pnpm/pnpm /usr/local/bin/pnpm
```

Por qué no se usa `corepack` está en la [teoría 06](../1-teoria/06-multi-stage-e-imagen-base.md#copiar-desde-otra-imagen). La versión
coincide con el campo `packageManager` de `package.json`.

pnpm escribirá `Update available!` durante el build. Ignóralo: la versión está fijada a propósito.

### Las dependencias

Express está en `dependencies`; prettier, en `devDependencies`. En producción solo hace falta la primera.
`pnpm install --frozen-lockfile --prod` instala eso y falla si el lock no coincide con el manifiesto.

## ✅ Requisitos verificables

Ejecuta cada comando desde tu carpeta de entrega. Cambia `books` por tu recurso.

**1. Construye sin avisos, con la versión como argumento**:

```bash
docker build --check . 2>&1 | tail -1
# Check complete, no warnings found.
docker build -q --build-arg APP_VERSION=1.0.0 -t s02-api:1.0.0 .
docker run --rm -i hadolint/hadolint:v2.17.0 < Dockerfile; echo "código $?"
# código 0
```

**2. La API responde con tu dominio y su versión**:

```bash
docker run -d --name s02-api -p 127.0.0.1:3000:3000 s02-api:1.0.0
sleep 3
curl -s http://127.0.0.1:3000/; echo
# {"name":"biblioteca-api","version":"1.0.0"}
curl -s http://127.0.0.1:3000/books/2; echo
# {"id":2,"title":"La vorágine"}
curl -s -w ' %{http_code}\n' -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:3000/books
# {"error":"title is required"} 400
```

**3. Corre sin root y no puede modificar su código**:

```bash
docker exec s02-api id -u
# 1000
docker exec s02-api touch /app/src/x
# touch: /app/src/x: Permission denied
```

**4. Dice que está sana**:

```bash
docker inspect s02-api --format '{{.State.Health.Status}}'
# healthy
```

**5. Termina rápido y con código 0**:

```bash
time docker stop s02-api
# s02-api
# real	0m0.303s
docker inspect s02-api --format '{{.State.ExitCode}}'
# 0
docker logs s02-api | tail -1
# SIGTERM recibido, cierro
docker rm s02-api
```

**6. Dentro solo está lo necesario**: ni pnpm, ni prettier, ni tu `README.md`.

```bash
docker run --rm s02-api:1.0.0 ls -A
# node_modules
# package.json
# src
docker run --rm s02-api:1.0.0 sh -c 'ls node_modules; command -v pnpm; echo "pnpm: $?"'
# express
# pnpm: 127
```

**7. Tu parte pesa menos de 10 MB**. La base ocupa 244 MB, así que el total queda por debajo de 254:

```bash
docker image ls s02-api:1.0.0 --format '{{.Size}}'
# 250MB
```

**8. Cambiar el código no reinstala las dependencias**, aunque cambie también la versión:

```bash
echo '// cambio' >> src/index.js
docker build --progress=plain --build-arg APP_VERSION=1.0.1 -t s02-api:1.0.1 . 2>&1 | grep -A1 'pnpm install'
# #10 [deps 6/6] RUN pnpm install --frozen-lockfile --prod
# #10 CACHED
```

**9. La imagen dice qué versión es**, con la etiqueta del estándar OCI:

```bash
docker image inspect s02-api:1.0.0 --format '{{index .Config.Labels "org.opencontainers.image.version"}}'
# 1.0.0
```

Al terminar, borra lo que creaste: `docker image rm s02-api:1.0.0 s02-api:1.0.1`.

## 🎨 Criterios de calidad

- Cada bloque del Dockerfile lleva un comentario que dice **por qué** está ahí o por qué va en ese orden
- `.dockerignore` es una lista de permitidos
- El usuario va por número, y los archivos son de root
- La comprobación de salud usa algo que ya está en la imagen, sin instalar nada
- El `ARG` de la versión no rompe la caché de la instalación
- Todas las imágenes llevan versión exacta, también la de pnpm

## 💡 Adaptación a tu dominio

El dominio te lo asigna el instructor. Adapta el nombre de la API, el recurso con sus rutas y al menos dos registros inventados, y el
título en la `LABEL`. No hace falta añadir dependencias.

Los nombres `s02-api` de la imagen y el contenedor no cambian, para que los comandos de arriba sirvan tal cual.

## 🚦 Cómo entregarlo

Un repositorio con esta estructura:

```
├── README.md          cómo se construye y las respuestas de abajo
├── USO-IA.md
├── Dockerfile
├── .dockerignore
├── package.json
├── pnpm-lock.yaml
└── src/index.js
```

En el README respondes, con tus palabras:

1. ¿Qué hay en la etapa `deps` que no llega a la imagen final? Demuéstralo con un comando.
2. Mueve `COPY src/` a la primera etapa, antes de instalar, y repite el requisito 8. ¿Qué cambia y por qué?
3. Quita el manejador de `SIGTERM` y repite el requisito 5. Pega el tiempo y el código, y explica los dos.

En la sustentación construyes la imagen, el instructor cambia una línea del Dockerfile y tú predices qué requisito fallará.

## 🧯 Errores comunes

| Síntoma | Causa | Solución |
|---|---|---|
| `file with no instructions` | El `Dockerfile` del starter solo tiene comentarios | Completa los `TODO` 2 a 8 |
| `"/pnpm-lock.yaml": not found` | Tu `.dockerignore` no lo permite | Añade `!pnpm-lock.yaml` después del `*` |
| `pnpm: not found` en el `RUN` | Falta el enlace en `/usr/local/bin` | Revisa el `TODO 3` |
| `ERR_PNPM_OUTDATED_LOCKFILE` | `package.json` y el lock no coinciden | Recupera los dos del starter |
| `Cannot find package 'express'` | No copiaste `node_modules` desde `deps`, o fue a otra ruta | `COPY --from=deps /app/node_modules ./node_modules` |
| La salud se queda en `starting` y pasa a `unhealthy` | La ruta o el puerto del `HEALTHCHECK` no coinciden con los de la API | Prueba el mismo `wget` con `docker exec` |
| `docker stop` tarda 10 segundos | Falta el `TODO 10`, o el `CMD` está en forma shell | `docker top s02-api` y mira el PID 1 |
| La instalación se repite con cada versión | El `ARG` está antes del `RUN`, en la misma etapa | Decláralo en la etapa final, después de copiar |

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 05 — Optimizar Python con uv](../2-practicas/05-optimizar-python-con-uv.md) | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
