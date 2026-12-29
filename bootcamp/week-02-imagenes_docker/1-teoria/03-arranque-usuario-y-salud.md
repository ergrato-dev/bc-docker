# Arranque, usuario y salud

> Que una imagen funcione en tu equipo no basta. También importa qué proceso arranca, si sabe terminar, con qué usuario corre y
> cómo se sabe que está bien. Aquí están las instrucciones que lo deciden.

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Predecir qué se ejecuta al combinar `ENTRYPOINT`, `CMD` y los argumentos de `docker run`
- Explicar por qué un contenedor tarda diez segundos en parar, y arreglarlo
- Elegir entre `ARG` y `ENV`, y demostrar por qué ninguno guarda un secreto
- Ejecutar tu aplicación sin root
- Escribir un `HEALTHCHECK` y decir qué hace Docker cuando falla

## 1. Qué problema resuelve

Tu servicio funciona. Pero cada `docker stop` tarda diez segundos y corta las peticiones a medias. Corre como root, porque nadie
dijo otra cosa. `docker ps` dice `Up 3 hours` aunque la aplicación lleva dos sin responder. Y alguien encontró el token de un
servicio externo leyendo el historial de la imagen.

Son cuatro problemas distintos, y los cuatro se resuelven en el Dockerfile.

## 2. Cómo funciona

### ENTRYPOINT y CMD

Docker une las dos listas y ejecuta el resultado: **`ENTRYPOINT` + `CMD`**. Lo que escribes tras el nombre de la imagen
reemplaza a `CMD`, nunca a `ENTRYPOINT`.

| Dockerfile | `docker run img` | `docker run img -l /etc/passwd` |
|---|---|---|
| `CMD ["wc", "--help"]` | `wc --help` | Intenta ejecutar `-l` y falla |
| `ENTRYPOINT ["wc"]` | `wc` | `wc -l /etc/passwd` |
| `ENTRYPOINT ["wc"]` y `CMD ["--help"]` | `wc --help` | `wc -l /etc/passwd` |

- **Un servicio**: usa `CMD`. Es fácil de reemplazar cuando quieres abrir un shell para mirar.
- **Una herramienta**, que siempre es el mismo programa con distintos argumentos: `ENTRYPOINT`, y `CMD` con los argumentos
  por defecto.

Para cambiar el `ENTRYPOINT` en una ejecución existe `--entrypoint`.

Si tu imagen parte de otra, heredas las dos. Pero en cuanto defines un `ENTRYPOINT` propio, el `CMD` heredado se descarta.

### Forma exec y forma shell

```dockerfile
CMD ["node", "server.js"]
CMD node server.js
```

La primera es la **forma exec**: una lista JSON, con comillas dobles, que se ejecuta tal cual. La segunda es la **forma shell**:
Docker la convierte en `/bin/sh -c "node server.js"`, con un shell entre el kernel y tu programa. En la forma exec no se
expanden variables como `$PORT`; en la shell, sí.

### PID 1 y las señales

El primer proceso de un contenedor es su **PID 1**. Cuando ejecutas `docker stop`:

1. Docker envía `SIGTERM` **solo al PID 1**.
2. Espera diez segundos.
3. Si sigue vivo, envía `SIGKILL`, que no se puede capturar.

Dos cosas pueden salir mal:

- **El PID 1 es un shell.** Recibe la señal y no se la pasa a tu programa, que nunca se entera.
- **El PID 1 es tu programa y no captura la señal.** El kernel protege al PID 1: si no instaló un manejador para `SIGTERM`, la
  señal se ignora. Fuera de un contenedor, el mismo programa habría terminado.

Medido con el mismo servidor de Node, como harás en la [práctica 02](../2-practicas/02-variables-y-senales.md):

| PID 1 | ¿Captura `SIGTERM`? | `docker stop` | Código |
|---|:--:|--:|:--:|
| `sh -c "echo … && node server.js && echo …"` | Node sí, el shell no | 10,2 s | 137 |
| `node server.js` | No | 10,2 s | 137 |
| `node server.js` | Sí | 0,2 s | 0 |
| `docker-init` (`--init`), con Node debajo | No | 0,2 s | 143 |

137 es 128 + 9 (`SIGKILL`); 143 es 128 + 15 (`SIGTERM`).

> 💡 Verás escrito que la forma shell siempre rompe las señales. Depende del shell. Con un comando único, el `sh` de
> `node:24.24.0-alpine` se reemplaza a sí mismo por tu programa y la señal llega. El de Ubuntu 24.04 se queda delante. Usa la
> forma exec y no dependas de ello.

### Un script de arranque que no estorba

A veces necesitas preparar algo antes de lanzar el programa. El patrón es un script que termina en `exec "$@"`:

```sh
#!/bin/sh
set -e
echo "preparando"
exec "$@"
```

`"$@"` son los argumentos que recibe, es decir, tu `CMD`. `exec` reemplaza el shell por ese programa, que se queda con el PID 1.
Sin `exec` vuelves al primer caso de la tabla.

### ARG y ENV

| | `ARG` | `ENV` |
|---|---|---|
| Existe al construir | Sí | Sí |
| Existe en el contenedor | No | Sí |
| Se cambia con | `docker build --build-arg` | `docker run -e` |
| Para qué | Una versión, una opción del build | La configuración de la aplicación |

Para que un valor del build llegue al contenedor, pásalo de uno a otro:

```dockerfile
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
```

Un `ARG` escrito antes de `FROM` solo sirve en los `FROM`. Si lo necesitas dentro de la etapa, decláralo otra vez.

### Ninguno guarda secretos

`ENV` queda en la configuración y lo lee cualquiera con `docker image inspect`. `ARG` parece más discreto porque no llega al
contenedor, pero queda en el historial:

```bash
docker build -q --build-arg API_TOKEN=cambiame -t s02-secret:arg .
docker history --no-trunc --format '{{.CreatedBy}}' s02-secret:arg | grep cambiame
# RUN |1 API_TOKEN=cambiame /bin/sh -c echo "descargo algo con el token" > /log.txt # buildkit
# ARG API_TOKEN=cambiame
```

`RUN unset API_TOKEN` tampoco sirve: afecta a ese shell, y el valor sigue en la configuración. BuildKit te avisa:

```
SecretsUsedInArgOrEnv: Do not use ARG or ENV instructions for sensitive data (ARG "API_TOKEN") (line 2)
```

Un secreto que hace falta **al arrancar** se pasa al crear el contenedor. Uno que hace falta **al construir** necesita los
secretos de BuildKit, que son tema de la semana 03.

### USER

Si nadie dice otra cosa, tu proceso corre como root. Los namespaces lo contienen, pero un fallo en la aplicación le da a un
atacante permiso para cambiar cualquier archivo del contenedor y le facilita el camino si encuentra otro fallo para salir.

```dockerfile
COPY server.js ./
USER 1000:1000
CMD ["node", "server.js"]
```

- Desde `USER`, los `RUN` siguientes y el proceso final usan ese usuario. Instala antes y cambia después.
- `COPY` deja los archivos como propiedad de root **aunque `USER` esté antes**. Es lo que quieres: la aplicación lee su código
  pero no puede modificarlo.
- Si debe escribir en una carpeta, dale solo esa: `COPY --chown=1000:1000 data/ ./data/`.
- El número es mejor que el nombre: funciona en imágenes sin `/etc/passwd`, y otras herramientas pueden comprobar que no es 0.

Las imágenes de Node traen el usuario `node`, con el 1000. En las demás, un número como `10001` funciona sin crear nada.

### HEALTHCHECK

Docker sabe si el proceso está vivo, no si responde. `HEALTHCHECK` le da una pregunta que hacer dentro del contenedor:

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --start-interval=1s --retries=3 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:3000/health"]
```

| Opción | Qué controla |
|---|---|
| `--interval` | Cada cuánto pregunta, una vez arrancado |
| `--timeout` | Cuánto espera cada respuesta |
| `--start-period` | Margen inicial en el que los fallos no cuentan |
| `--start-interval` | Cada cuánto pregunta durante ese margen |
| `--retries` | Fallos seguidos para pasar a `unhealthy` |

El comando devuelve 0 si está bien y 1 si no. Tres detalles que se olvidan:

- **Docker no reinicia un contenedor `unhealthy`.** Solo lo marca. Quien actúa es otro: Compose, al esperar a un servicio
  (semana 08), o Swarm (semana 15).
- El programa que uses tiene que existir **en la imagen**. Alpine trae `wget`; `node:24.24.0-slim` no trae ni `wget` ni `curl`.
- Pregunta por `127.0.0.1`, desde dentro. No comprueba que el puerto esté bien publicado.

## 3. Cómo se usa

### Ver qué arranca de verdad

```bash
docker image inspect s02-wc:1 --format '{{json .Config.Entrypoint}} {{json .Config.Cmd}}'
# ["wc"] ["--help"]
docker top s02-api -o pid,args
# PID                 COMMAND
# 591751              node src/index.js
```

Si en la segunda aparece `sh -c`, revisa la forma del `CMD`.

### Ver el usuario y la salud

```bash
docker exec s02-api id -u
# 1000
docker inspect s02-api --format '{{.State.Health.Status}}'
# healthy
```

`docker inspect s02-api --format '{{json .State.Health.Log}}'` enseña la salida de las últimas comprobaciones: ahí se lee por
qué falla.

### Capturar la señal

```js
process.on("SIGTERM", () => {
  server.close(() => process.exit(0));
});
```

`server.close` deja de aceptar conexiones y espera a las que están en curso. Uvicorn ya captura la señal por ti; Node, no.

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| `CMD node server.js && …` | El shell es el PID 1 y se queda la señal | Forma exec |
| Script de arranque sin `exec` | Lo mismo, y más difícil de ver | Terminar en `exec "$@"` |
| Subir el margen con `docker stop -t 60` | Espera más y corta igual | Capturar `SIGTERM` |
| Contraseña en `ENV` o `ARG` | Se lee en la configuración o en el historial | Pasarla al arrancar; en el build, secretos de BuildKit |
| `chmod -R 777` para poder usar `USER` | Cualquiera modifica tu código | `--chown` solo en la carpeta que se escribe |
| `HEALTHCHECK` que consulta la base de datos | Si cae la base, todas tus réplicas parecen rotas | Comprobar solo este proceso |

## ✅ Checklist de Verificación

- [ ] Sé qué parte reemplazan los argumentos de `docker run`
- [ ] Sé a qué proceso envía Docker `SIGTERM` y qué ocurre a los diez segundos
- [ ] Sé por qué un programa que no captura `SIGTERM` termina en tu equipo y no como PID 1
- [ ] Sé qué hace `exec "$@"`
- [ ] Sé dónde queda escrito un `ARG` y dónde un `ENV`
- [ ] Sé de quién son los archivos que trae `COPY` después de `USER`
- [ ] Sé qué hace Docker con un contenedor `unhealthy`

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Dockerfile básico](02-dockerfile-basico.md) | [Contexto de build y .dockerignore](04-contexto-de-build.md) |
