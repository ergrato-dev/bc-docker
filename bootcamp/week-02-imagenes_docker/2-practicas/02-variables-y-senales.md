# Práctica 02 — Variables, argumentos y señales

> Configuras la misma imagen de varias formas, encuentras un «secreto» que creías oculto y mides por qué unos contenedores paran al
> instante y otros tardan diez segundos.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Pasar una versión al construir y una configuración al arrancar
- Demostrar que `ARG` y `ENV` no guardan secretos
- Combinar `ENTRYPOINT` y `CMD` para hacer una herramienta
- Medir cuatro formas de parar un contenedor y explicar cada resultado
- Ejecutar sin root y con comprobación de salud

## 📋 Antes de empezar

- [Práctica 01](01-primera-imagen.md) terminada
- [Teoría 03](../1-teoria/03-arranque-usuario-y-salud.md) leída
- El puerto 3000 libre

---

## Paso 1: Una versión al construir, un saludo al arrancar

**Por qué**: `ARG` existe durante el build; `ENV`, también en el contenedor. La línea `ENV APP_VERSION=$APP_VERSION` pasa el valor de
uno a otro.

**Comando**:

```bash
mkdir -p ~/s02/02-variables && cd ~/s02/02-variables
echo '{ "type": "module" }' > package.json
cat > server.js <<'EOF'
import { createServer } from "node:http";

const { GREETING, APP_VERSION } = process.env;
let healthy = true;

const server = createServer((req, res) => {
  if (req.url === "/break") healthy = false;
  if (req.url === "/health") res.statusCode = healthy ? 200 : 503;
  res.end(`${GREETING} (versión ${APP_VERSION})\n`);
});

server.listen(3000, () => console.log(`PID ${process.pid} escuchando`));

if (process.env.HANDLE_SIGTERM === "yes") {
  process.on("SIGTERM", () => {
    console.log("SIGTERM recibido, cierro");
    server.close(() => process.exit(0));
  });
}
EOF
cat > Dockerfile <<'EOF'
FROM node:24.24.0-alpine
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION GREETING=Hola
WORKDIR /app
COPY package.json server.js ./
CMD ["node", "server.js"]
EOF
docker build -q -t s02-vars:dev .
docker build -q --build-arg APP_VERSION=1.4.0 -t s02-vars:1.4.0 .
```

**Verifica**: `env` reemplaza al `CMD` y enseña las variables del contenedor.

```bash
docker run --rm s02-vars:dev env | grep -E 'APP_VERSION|GREETING'
# APP_VERSION=dev
# GREETING=Hola
docker run --rm -e GREETING=Buenas s02-vars:1.4.0 env | grep -E 'APP_VERSION|GREETING'
# APP_VERSION=1.4.0
# GREETING=Buenas
```

Una sola imagen, dos saludos. La versión quedó grabada al construir; el saludo se cambió al arrancar, sin reconstruir.

---

## Paso 2: Buscar un secreto

**Por qué**: `ARG` no llega al contenedor, y por eso parece un buen sitio para un token. Compruébalo tú.

**Comando**: el token es `cambiame`, inventado.

```bash
cat > Dockerfile.arg <<'EOF'
FROM alpine:3.25.1
ARG API_TOKEN
RUN echo "descargo algo con el token" > /log.txt
EOF
docker build -q --build-arg API_TOKEN=cambiame -f Dockerfile.arg -t s02-secret:arg .
docker run --rm s02-secret:arg env | grep -c TOKEN
# 0
```

En el contenedor no está. Ahora mira el historial:

```bash
docker history --no-trunc --format '{{.CreatedBy}}' s02-secret:arg | grep cambiame
# RUN |1 API_TOKEN=cambiame /bin/sh -c echo "descargo algo con el token" > /log.txt # buildkit
# ARG API_TOKEN=cambiame
```

El `RUN` ni siquiera usa el token, y aun así quedó anotado.

**Verifica**: prueba con `ENV` y con un intento de borrarlo.

```bash
printf 'FROM alpine:3.25.1\nENV API_TOKEN=cambiame\nRUN unset API_TOKEN\n' > Dockerfile.env
docker build -q -f Dockerfile.env -t s02-secret:env .
docker image inspect s02-secret:env --format '{{json .Config.Env}}'
# ["PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin","API_TOKEN=cambiame"]
docker build --check -f Dockerfile.env . 2>&1 | grep WARN
# WARNING: SecretsUsedInArgOrEnv - https://docs.docker.com/go/dockerfile/rule/secrets-used-in-arg-or-env/
```

La forma correcta de usar un secreto en un build llega en la semana 03. De momento, la regla es que no entre.

---

## Paso 3: Una herramienta con ENTRYPOINT y CMD

**Por qué**: cuando la imagen **es** un programa, quieres pasarle solo los argumentos.

**Comando**:

```bash
printf 'FROM alpine:3.25.1\nENTRYPOINT ["wc"]\nCMD ["--help"]\n' > Dockerfile.wc
docker build -q -f Dockerfile.wc -t s02-wc:1 .
docker run --rm s02-wc:1 2>&1 | sed -n '3p'
# Usage: wc [-cmlwL] [FILE]...
printf 'uno dos\n' | docker run --rm -i s02-wc:1 -w
# 2
```

Sin argumentos usa `--help`. Con `-w`, ese argumento reemplaza al `CMD` y `wc` sigue en su sitio.

**Verifica**: predice qué hace esta orden antes de ejecutarla.

```bash
docker run --rm s02-wc:1 cat /etc/alpine-release
#         1         1         7 /etc/alpine-release
#         1         1         7 total
# wc: cat: No such file or directory
docker run --rm --entrypoint cat s02-wc:1 /etc/alpine-release
# 3.25.1
```

La primera ejecutó `wc cat /etc/alpine-release`: `cat` era un argumento más.

---

## Paso 4: Medir cuatro formas de parar

**Por qué**: `docker stop` avisa con `SIGTERM` al PID 1 y, a los diez segundos, mata. Que tarde o no depende de quién es ese PID 1 y de
si escucha.

**Comando**: una imagen con la forma shell y una función que mide.

```bash
sed 's/^CMD.*/CMD echo "arrancando" \&\& node server.js \&\& echo "fin"/' Dockerfile > Dockerfile.shell
docker build -q -f Dockerfile.shell -t s02-vars:shell .

measure() {
  docker run -d --name s02-sig "$@" > /dev/null
  sleep 2
  docker exec s02-sig ps -o pid,args | grep -v 'ps -o'
  start=$(date +%s)
  docker stop s02-sig > /dev/null
  echo "=> $(( $(date +%s) - start )) s, código $(docker inspect s02-sig --format '{{.State.ExitCode}}')"
  docker rm s02-sig > /dev/null
}
```

Ejecuta los cuatro casos. `HANDLE_SIGTERM=yes` activa el manejador de `server.js`:

```bash
measure -e HANDLE_SIGTERM=yes s02-vars:shell
# PID   COMMAND
#     1 /bin/sh -c echo "arrancando" && node server.js && echo "fin"
#     8 {MainThread} node server.js
# => 10 s, código 137
measure s02-vars:dev
# PID   COMMAND
#     1 {MainThread} node server.js
# => 10 s, código 137
measure -e HANDLE_SIGTERM=yes s02-vars:dev
# PID   COMMAND
#     1 {MainThread} node server.js
# => 0 s, código 0
measure --init s02-vars:dev
# PID   COMMAND
#     1 /sbin/docker-init -- docker-entrypoint.sh node server.js
#     7 {MainThread} node server.js
# => 0 s, código 143
```

Los segundos pueden variar en uno, porque la función redondea.

**Verifica**: completa la tabla con tus palabras antes de seguir.

| Caso | PID 1 | ¿Por qué tardó o no? |
|---|---|---|
| Shell, con manejador | `sh` | |
| Exec, sin manejador | `node` | |
| Exec, con manejador | `node` | |
| `--init`, sin manejador | `docker-init` | |

En el primero, Node tenía el manejador, pero la señal nunca le llegó. En el segundo le llegó, y el kernel la descartó porque el PID 1
no la captura. `--init` pone delante un proceso mínimo que sí la reenvía: Node ya no es el PID 1 y termina como cualquier programa.
Para en seco, eso sí, sin acabar las peticiones en curso.

---

## Paso 5: Sin root y con salud

**Por qué**: es la forma final de un servicio. Corre con un usuario sin privilegios, captura la señal y dice si responde.

**Comando**: los intervalos son cortos para no esperar; en un servicio real serían de 30 segundos.

```bash
cat > Dockerfile.final <<'EOF'
FROM node:24.24.0-alpine
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION GREETING=Hola HANDLE_SIGTERM=yes
WORKDIR /app
COPY package.json server.js ./
USER 1000:1000
HEALTHCHECK --interval=5s --timeout=2s --start-period=10s --start-interval=1s --retries=2 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:3000/health"]
CMD ["node", "server.js"]
EOF
docker build -q -f Dockerfile.final --build-arg APP_VERSION=1.5.0 -t s02-vars:1.5.0 .
docker run -d --name s02-vars -p 127.0.0.1:3000:3000 s02-vars:1.5.0
sleep 4
docker ps --filter name=s02-vars --format '{{.Status}}'
# Up 4 seconds (healthy)
```

**Verifica**: el proceso no es root y no puede cambiar su código.

```bash
docker exec s02-vars id
# uid=1000(node) gid=1000(node) groups=1000(node)
docker exec s02-vars sh -c 'echo x > /app/x'
# sh: line 0: can't create /app/x: Permission denied
```

---

## Paso 6: Romper la salud

**Por qué**: hay que saber qué hace Docker con un contenedor enfermo, que es menos de lo que se suele creer.

**Comando**: `/break` hace que `/health` responda 503.

```bash
curl -s http://127.0.0.1:3000/break
# Hola (versión 1.5.0)
sleep 12
docker ps --filter name=s02-vars --format '{{.Status}}'
# Up 18 seconds (unhealthy)
```

**Verifica**: lee el motivo y comprueba si Docker hizo algo.

```bash
docker inspect s02-vars --format '{{json .State.Health}}' | jq -c '{Status, FailingStreak, last: .Log[-1].Output}'
# {"Status":"unhealthy","FailingStreak":2,"last":"wget: server returned error: HTTP/1.1 503 Service Unavailable\n"}
docker inspect s02-vars --format '{{.State.Running}} {{.RestartCount}}'
# true 0
curl -s http://127.0.0.1:3000/
# Hola (versión 1.5.0)
```

`FailingStreak` sigue subiendo mientras falle. El contenedor sigue en marcha, no se reinició y sigue recibiendo tráfico. `unhealthy` es información; actuar le toca a otra herramienta.

---

## ✅ Resultado

- [ ] Sabes qué valor se fija al construir y cuál se puede cambiar al arrancar
- [ ] Encontraste `cambiame` en el historial y en la configuración
- [ ] Sabes explicar los cuatro resultados del paso 4
- [ ] Tu servicio corre como 1000 y no puede escribir en `/app`
- [ ] Sabes qué no hace Docker con un contenedor `unhealthy`

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `APP_VERSION` sigue en `dev` | Escribiste mal el nombre en `--build-arg`: el build no falla por eso | Copia el nombre tal cual del `ARG` |
| El caso shell para al instante | El `CMD` quedó con un solo comando, y el `sh` de Alpine cede el PID 1 | Comprueba con `cat Dockerfile.shell` que están los dos `&&` |
| `Conflict. The container name "/s02-sig" is already in use` | Interrumpiste `measure` a medias | `docker rm -f s02-sig` |
| Se queda en `health: starting` | La aplicación no arrancó o la ruta no existe | `docker logs s02-vars` |
| `jq: command not found` | No está instalado | Quita la tubería y lee el JSON completo |

## 🧹 Limpieza

```bash
docker rm -f s02-vars
docker image rm s02-vars:dev s02-vars:1.4.0 s02-vars:1.5.0 s02-vars:shell s02-wc:1 s02-secret:arg s02-secret:env
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 01 — Primera imagen](01-primera-imagen.md) | [Práctica 03 — Contexto y .dockerignore](03-contexto-y-dockerignore.md) |
