# Comandos esenciales

> Con una docena de comandos cubres casi todo el trabajo diario. Lo que cuesta no es memorizarlos, sino
> saber en qué estado está un contenedor y qué comando lo lleva al siguiente.

![Estados de un contenedor: creado, en marcha, pausado, parado y borrado, con el comando que lleva de uno a otro](../0-assets/03-ciclo-vida-contenedor.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Escribir un `docker run` y explicar cada una de sus opciones
- Llevar un contenedor por todos sus estados y decir qué se conserva en cada uno
- Leer logs, ejecutar comandos y consultar la configuración de un contenedor
- Interpretar los códigos de salida más comunes
- Limpiar por nombre, sin tocar lo que no es tuyo

## 1. Qué problema resuelve

Cuando un contenedor no hace lo que esperas, la tentación es borrarlo y repetir el `docker run` con algún
cambio. A veces funciona, y no sabes por qué. Con cuatro preguntas en orden se llega antes:

1. ¿Existe y en qué estado está? `docker ps -a`
2. ¿Qué dijo el programa? `docker logs`
3. ¿Cómo está configurado de verdad? `docker inspect`
4. ¿Qué se ve desde dentro? `docker exec`

Estos cuatro comandos, más los que mueven un contenedor de un estado a otro, son esta teoría.

## 2. Cómo funciona

### La forma de un comando

```
docker run [opciones] imagen [programa y argumentos]
```

El orden importa. Todo lo que va **antes** de la imagen es para Docker; todo lo que va **después** es para el
programa de dentro. Si pones una opción detrás de la imagen, Docker intenta ejecutarla:

```bash
docker run --rm alpine:3.25.1 --name s01-args    # antipatron
# ... exec: "--name": executable file not found in $PATH
```

Muchos comandos tienen una forma larga, agrupada por objeto, y una corta. Hacen lo mismo:
`docker container ls` y `docker ps`, `docker image ls` y `docker images`.

### Los estados

| Estado | Cómo se llega | Proceso | Capa de escritura |
|---|---|:--:|:--:|
| `created` | `docker create`, o un `run` que falló al arrancar | No | Sí |
| `running` | `docker run`, `docker start` | Sí | Sí |
| `paused` | `docker pause` | Congelado | Sí |
| `exited` | El programa terminó, `docker stop`, `docker kill` | No | Sí |
| Borrado | `docker rm` | No | **No** |

Lee la última columna: parar un contenedor conserva sus archivos; borrarlo, no. `docker run` crea siempre
uno **nuevo**; para volver a usar uno parado está `docker start`.

### Cómo se detiene

`docker stop` pide al proceso principal que termine enviándole una señal (`SIGTERM`, salvo que la imagen
declare otra). Si a los 10 segundos sigue vivo, el kernel lo mata con `SIGKILL`.

Un programa que ignora la señal hace que cada `stop` tarde 10 segundos. Le pasa a los que corren como PID 1 sin
haber previsto la señal, porque el kernel no aplica al PID 1 la acción por defecto. La opción `--init` pone
delante un proceso mínimo que sí la reenvía.

### Códigos de salida

| Código | Qué pasó |
|:--:|---|
| 0 | El programa terminó bien |
| 1 a 124 | El programa falló; el significado lo pone él |
| 125 | Falló Docker antes de arrancar: nombre repetido, puerto ocupado, opción errónea |
| 126 | El archivo existe pero no se puede ejecutar |
| 127 | El programa no existe en la imagen |
| 137 | Murió con `SIGKILL` (128 + 9): falta de memoria, `docker kill` o un `stop` que agotó el plazo |
| 143 | Terminó con `SIGTERM` (128 + 15): un `stop` normal |

## 3. Cómo se usa

### Crear: run

```bash
docker run -d --name s01-web -p 127.0.0.1:8080:80 nginx:1.30.9-alpine
```

| Opción | Qué hace |
|---|---|
| `-d` | Deja el contenedor en segundo plano y devuelve la terminal |
| `--name s01-web` | Le pone un nombre; sin ella, Docker inventa uno |
| `-p 127.0.0.1:8080:80` | Publica el puerto 80 del contenedor en el 8080 de tu equipo, solo para tu equipo |
| `--rm` | Borra el contenedor cuando termina |
| `-it` | Conecta tu teclado y una terminal: para sesiones interactivas |
| `-e CLAVE=valor` | Define una variable de entorno |
| `--memory 256m` | Limita la memoria |
| `--network s01-net` | Lo conecta a una red propia |

El orden de `-p` es **equipo:contenedor**. Sin una dirección delante, `-p 8080:80` escucha en todas las interfaces y
cualquiera en tu red puede entrar. En este bootcamp se escribe siempre `127.0.0.1`.

Usa `--rm` en lo que ejecutas una vez y no quieres conservar. No la uses en lo que quizá tengas que
diagnosticar: al borrarse el contenedor desaparecen también sus logs.

### Mirar: ps, logs, inspect

```bash
docker ps
# solo los que están en marcha
docker ps -a --filter name=s01-
# todos los tuyos, también los parados
docker logs --tail 20 s01-web
# las últimas 20 líneas
docker logs -f --since 5m s01-web
# las de los últimos 5 minutos y las que vayan llegando; Ctrl+C deja de mirar, no detiene nada
```

Docker guarda lo que el programa escribe en su **salida estándar** y en su **salida de error**. Si un
programa escribe sus logs en un archivo, `docker logs` no muestra nada.

`docker inspect` devuelve un JSON largo con toda la configuración. Con `--format` pides solo un dato:

```bash
docker inspect s01-web --format '{{.State.Status}} {{.State.ExitCode}}'
# running 0
docker inspect s01-web --format '{{json .NetworkSettings.Ports}}'
# {"80/tcp":[{"HostIp":"127.0.0.1","HostPort":"8080"}]}
```

### Entrar: exec

`exec` lanza un proceso **más** dentro de un contenedor que ya está en marcha:

```bash
docker exec s01-web nginx -v
# nginx version: nginx/1.30.9
docker exec -it s01-web sh
# abre una shell; escribe exit para salir y el contenedor sigue
```

La diferencia con `run`: `run` crea un contenedor y `exec` no. Si el contenedor está parado, `exec` falla.

Muchas imágenes pequeñas no traen `bash`. Alpine trae `sh`; algunas no traen ninguna shell.

### Mover: stop, start, restart, rm

```bash
docker stop s01-web       # pide terminar y espera
docker start s01-web      # arranca el mismo, con sus archivos
docker restart s01-web    # las dos cosas
docker stop s01-web
docker rm s01-web         # borra el contenedor y su capa de escritura
```

`docker rm -f` mata y borra en un paso. Es práctico para contenedores de laboratorio. En una base de datos
con datos que te importan, para primero con `stop`.

### Imágenes: pull, images, rm

```bash
docker pull alpine:3.25.1
docker images alpine:3.25.1
# IMAGE           ID             DISK USAGE   CONTENT SIZE   EXTRA
# alpine:3.25.1   deacde40308b       13.1MB         3.97MB
docker image inspect alpine:3.25.1 --format '{{.Architecture}} {{json .Config.Cmd}}'
# amd64 ["/bin/sh"]
```

`docker run` descarga la imagen si falta, así que `pull` solo hace falta para adelantarlo.
`docker image rm` borra una imagen y se niega si algún contenedor, aunque esté parado, la usa.

### Limpiar por nombre

Los contenedores parados y las imágenes viejas ocupan disco. Mira primero cuánto:

```bash
docker system df
```

Después borra **lo que sabes que es tuyo**. Un prefijo común hace que sea fácil:

```bash
docker ps -a --filter name=s01- --format '{{.Names}}'
# revisa la lista antes de borrar
docker rm -f -v s01-web s01-db
```

`-v` borra también los volúmenes anónimos del contenedor. Sin ella, imágenes como la de PostgreSQL dejan
uno huérfano cada vez.

> ⚠️ Los comandos `prune` borran todo lo que no esté en uso **en ese momento**, en todo el equipo. Un
> contenedor parado de otro proyecto cuenta como «sin uso». Tenlo claro antes de ejecutarlos, y no los
> pongas nunca en un script.

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Repetir `docker run` para «volver a arrancar» | Crea otro contenedor, o falla porque el nombre ya existe | `docker start` |
| ❌ `docker rm -f $(docker ps -aq)` | Borra los contenedores de todos tus proyectos | `docker rm -f` con los nombres |
| Contenedores sin `--name` | Acabas con `festive_morse` y no sabes qué es | Un nombre con prefijo: `s01-web` |
| Usar `--rm` en un contenedor que falla | Los logs se borran con él | Sin `--rm` hasta entender el fallo |
| ❌ `-p 5432:5432` en una base de datos | La expones a toda tu red | No publiques el puerto, o usa `127.0.0.1:5432:5432` |

## ✅ Checklist de Verificación

- [ ] Sé qué parte de un `docker run` lee Docker y cuál lee el programa
- [ ] Sé decir qué conserva un contenedor parado y qué pierde uno borrado
- [ ] Sé la diferencia entre `run`, `start` y `exec`
- [ ] Sé qué indica un código 125, un 127 y un 137
- [ ] Sé por qué escribo `127.0.0.1` al publicar un puerto
- [ ] Sé borrar solo mis contenedores, y sus volúmenes anónimos
- [ ] Sé las cuatro preguntas, en orden, para diagnosticar un contenedor

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Instalación](04-instalacion.md) | [Práctica 01 — Primer contenedor](../2-practicas/01-primer-contenedor.md) |
