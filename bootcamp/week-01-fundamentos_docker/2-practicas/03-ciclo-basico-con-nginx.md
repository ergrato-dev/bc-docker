# Práctica 03 — Ciclo básico con nginx

> Llevas un servidor web por toda su vida: crearlo, arrancarlo, leer sus logs, cambiarlo por dentro, pararlo y
> borrarlo. En cada paso compruebas qué se conserva y qué se pierde.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Publicar un servicio en `127.0.0.1` y saber qué lado del `-p` es el tuyo
- Leer los logs de un servidor y separar accesos de errores
- Cambiar un archivo en un contenedor en marcha y ver cuándo sobrevive ese cambio
- Distinguir `stop`, `pause`, `kill` y `rm` por lo que hacen

## 📋 Antes de empezar

- [Práctica 02](02-explorar-imagenes.md) terminada y [teoría 05](../1-teoria/05-comandos-esenciales.md) leída
- El puerto 8080 de tu equipo está libre. Si `curl` responde algo, usa otro, por ejemplo 18080, en toda la práctica:

```bash
curl -sS -m 3 http://127.0.0.1:8080/
# curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Connection refused
```

---

## Paso 1: Crear sin arrancar

**Por qué**: `docker run` son dos comandos en uno: `create` y `start`. Separarlos una vez te deja ver el estado
`Created`, que volverás a encontrar en la práctica 05 cuando un contenedor no consiga arrancar.

**Comando**:

```bash
docker create --name s01-web -p 127.0.0.1:8080:80 nginx:1.30.9-alpine
# 38e017df213a...
docker ps -a --filter name=s01-web --format '{{.Names}} | {{.Status}}'
# s01-web | Created
docker start s01-web
# s01-web
```

**Verifica**:

```bash
docker ps --filter name=s01-web --format '{{.Names}} | {{.Status}} | {{.Ports}}'
# s01-web | Up 1 second | 127.0.0.1:8080->80/tcp
curl -sI http://127.0.0.1:8080/ | head -2
# HTTP/1.1 200 OK
# Server: nginx/1.30.9
```

Lee `127.0.0.1:8080->80/tcp` de izquierda a derecha: lo que llega al 8080 de tu equipo va al 80 del contenedor. El
`127.0.0.1` hace que solo tu equipo pueda entrar.

---

## Paso 2: Leer los logs

**Por qué**: nginx escribe los accesos en la salida estándar y los errores en la salida de error. Docker guarda las
dos, y puedes separarlas como en cualquier programa.

**Comando**: provoca un acceso bueno y uno malo, y mira qué queda.

```bash
curl -s -o /dev/null http://127.0.0.1:8080/
curl -s -o /dev/null http://127.0.0.1:8080/no-existe
docker logs s01-web 2>/dev/null | tail -2
# 172.17.0.1 - - [29/Dec/2026:05:39:52 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/7.81.0" "-"
# 172.17.0.1 - - [29/Dec/2026:05:39:52 +0000] "GET /no-existe HTTP/1.1" 404 153 "-" "curl/7.81.0" "-"
```

**Verifica**: el motivo del 404 está en la salida de error.

```bash
docker logs s01-web 2>&1 >/dev/null | grep -c 'no-existe" failed (2: No such file or directory)'
# 1
```

---

## Paso 3: Mirar y cambiar por dentro

**Por qué**: `docker exec` lanza otro proceso en el contenedor que ya está en marcha. Lo usas para mirar y, aquí, para
cambiar la portada. El cambio va a la capa de escritura del contenedor.

**Comando**:

```bash
docker exec s01-web ls /usr/share/nginx/html
# 50x.html
# index.html
docker exec s01-web sh -c 'echo "<h1>Hola desde s01-web</h1>" > /usr/share/nginx/html/index.html'
```

El `sh -c '...'` es necesario: sin él, la redirección `>` la haría la shell de tu equipo, en tu disco.

**Verifica**:

```bash
curl -s http://127.0.0.1:8080/
# <h1>Hola desde s01-web</h1>
docker diff s01-web | grep index.html
# C /usr/share/nginx/html/index.html
```

---

## Paso 4: Parar y volver a arrancar

**Por qué**: `stop` pide a nginx que termine y espera a que lo haga. El contenedor queda parado, con sus archivos. El
puerto se libera y la página deja de responder.

**Comando**:

```bash
docker stop s01-web
# s01-web
docker inspect s01-web --format '{{.State.Status}} {{.State.ExitCode}}'
# exited 0
curl -sS -m 3 http://127.0.0.1:8080/
# curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Connection refused
docker start s01-web
# s01-web
```

**Verifica**: tu portada sigue ahí.

```bash
sleep 1; curl -s http://127.0.0.1:8080/
# <h1>Hola desde s01-web</h1>
```

---

## Paso 5: Pausar no es parar

**Por qué**: `pause` congela los procesos sin terminarlos. El puerto sigue abierto, así que el cliente no recibe un
rechazo: se queda esperando. Reconocer esa diferencia te ayudará a diagnosticar.

**Comando**:

```bash
docker pause s01-web
# s01-web
docker ps --filter name=s01-web --format '{{.Status}}'
# Up 25 seconds (Paused)
curl -sS -m 2 http://127.0.0.1:8080/
# curl: (28) Operation timed out after 2001 milliseconds with 0 bytes received
docker unpause s01-web
# s01-web
```

**Verifica**:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/
# 200
```

---

## Paso 6: Borrar y recrear

**Por qué**: al borrar el contenedor se va su capa de escritura, y tu portada con ella. Uno nuevo sale de la imagen, que
nunca cambió. Es la diferencia más importante de la semana.

**Comando**: `docker rm` se niega mientras esté en marcha. Para primero.

```bash
docker rm s01-web
# Error response from daemon: cannot remove container "s01-web": container is running: stop the
# container before removing or force remove
docker stop s01-web
# s01-web
docker rm s01-web
# s01-web
docker run -d --name s01-web -p 127.0.0.1:8080:80 nginx:1.30.9-alpine
# 01168a4c2546...
```

**Verifica**: ha vuelto la portada de fábrica.

```bash
sleep 1; curl -s http://127.0.0.1:8080/ | grep title
# <title>Welcome to nginx!</title>
```

---

## Paso 7: Matar

**Por qué**: `kill` envía `SIGKILL`, que el programa no puede atender: no cierra conexiones ni guarda nada. Compáralo
con el código 0 que dejó `stop` en el paso 4.

**Comando**:

```bash
docker kill s01-web
# s01-web
```

**Verifica**: 137 es 128 + 9, el número de `SIGKILL`.

```bash
docker inspect s01-web --format '{{.State.Status}} {{.State.ExitCode}}'
# exited 137
```

---

## ✅ Resultado

- [ ] Sabes leer `127.0.0.1:8080->80/tcp` y explicar cada parte
- [ ] Encuentras en los logs un acceso y el motivo de un error
- [ ] Sabes por qué tu portada sobrevivió al `stop` y no al `rm`
- [ ] Distingues, por lo que responde `curl`, un contenedor parado de uno pausado
- [ ] Sabes por qué `stop` dejó un 0 y `kill` un 137

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `Bind for 127.0.0.1:8080 failed: port is already allocated` | Otro contenedor usa el puerto | `docker ps --filter publish=8080` te dice cuál; usa otro puerto |
| `failed to bind host port ... address already in use` | Lo usa un programa que no es un contenedor | Usa otro puerto, por ejemplo `127.0.0.1:18080:80` |
| `curl: (56) Recv failure: Connection reset by peer` | Escribiste mal el lado derecho de `-p`, o nginx aún está arrancando | Repite en un segundo; si sigue, revisa que termine en `:80` |
| La portada aparece en tu carpeta y no en el contenedor | Faltó `sh -c '...'` en el `exec` | Borra ese archivo de tu equipo y repite el paso 3 |

## 🧹 Limpieza

```bash
docker rm s01-web
# s01-web
docker ps -a --filter name=s01- --format '{{.Names}}'
# (sin salida)
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 02 — Explorar imágenes](02-explorar-imagenes.md) | [Práctica 04 — Aislamiento por dentro](04-aislamiento-por-dentro.md) |
