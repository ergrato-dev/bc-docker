# Práctica 01 — Primer contenedor

> Creas tus primeros contenedores y miras qué queda de ellos cuando terminan. Al acabar sabrás por qué un
> contenedor «desaparece» y por qué, en realidad, sigue ahí.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Ejecutar un contenedor y seguir, en su salida, el camino que hizo Docker
- Ver un contenedor terminado, leer sus logs y su código de salida
- Trabajar dentro de un contenedor con una shell interactiva
- Comprobar que cada `docker run` crea un contenedor nuevo, con sus propios archivos

## 📋 Antes de empezar

- [Teoría 01](../1-teoria/01-introduccion-contenedores.md) a [04](../1-teoria/04-instalacion.md) leídas y Docker instalado
- Cliente y servidor responden:

```bash
docker version --format '{{.Client.Version}} {{.Server.Version}}'
# 29.10.2 29.10.2
docker ps -a --filter name=s01- --format '{{.Names}}'
# (sin salida: no hay restos de un intento anterior)
```

Todos los contenedores de la semana llevan el prefijo `s01-`. Así sabes cuáles son tuyos y puedes borrarlos sin
tocar otros.

---

## Paso 1: Ejecutar una imagen que no tienes

**Por qué**: `docker run` busca la imagen en tu equipo y, si no está, la descarga. La salida te enseña las dos
cosas. Las líneas numeradas del mensaje son el recorrido de la [teoría 03](../1-teoria/03-arquitectura-docker.md#el-camino-de-un-docker-run).

**Comando**:

```bash
docker run --name s01-hello hello-world:linux
# Unable to find image 'hello-world:linux' locally
# linux: Pulling from library/hello-world
# ...
# Status: Downloaded newer image for hello-world:linux
#
# Hello from Docker!
# This message shows that your installation appears to be working correctly.
# ...
```

**Verifica**: la imagen se quedó en tu equipo, así que la próxima vez no habrá descarga.

```bash
docker image ls --format '{{.Repository}}:{{.Tag}}' hello-world
# hello-world:linux
```

---

## Paso 2: Encontrar el contenedor que terminó

**Por qué**: el programa imprimió su mensaje y acabó, y el contenedor se detuvo con él. `docker ps` solo enseña los
que están en marcha; con `-a` aparecen también los parados. Su configuración y sus logs se conservan hasta que lo
borres.

**Comando**:

```bash
docker ps --filter name=s01- --format '{{.Names}}'
# (sin salida)
docker ps -a --filter name=s01- --format '{{.Names}} | {{.Image}} | {{.Status}}'
# s01-hello | hello-world:linux | Exited (0) 12 seconds ago
docker logs s01-hello | head -2
#
# Hello from Docker!
```

**Verifica**:

```bash
docker inspect s01-hello --format '{{.State.Status}} {{.State.ExitCode}}'
# exited 0
```

Código 0: terminó bien. Que un contenedor esté parado no significa que haya fallado.

---

## Paso 3: Un nombre, un contenedor

**Por qué**: `docker run` siempre **crea**. Si repites el comando con el mismo nombre, Docker se niega, y es una
suerte: te avisa de que ya tenías uno. El código 125 dice que falló Docker, no el programa.

**Comando**:

```bash
docker run --name s01-hello hello-world:linux
# docker: Error response from daemon: Conflict. The container name "/s01-hello" is already in use by
# container "2960487c042e...". You have to remove (or rename) that container to be able to reuse that name.
echo "código $?"
# código 125
docker start -a s01-hello | head -2
#
# Hello from Docker!
```

`docker start` vuelve a arrancar el que ya existe; `-a` conecta su salida a tu terminal.

**Verifica**: sigue habiendo un solo contenedor.

```bash
docker ps -aq --filter name=s01-hello | wc -l
# 1
```

---

## Paso 4: Otra distribución en un segundo

**Por qué**: lo que va después de la imagen es el programa que quieres ejecutar dentro. Con `--rm` el contenedor se
borra al terminar: es lo cómodo para órdenes sueltas.

**Comando**:

```bash
docker run --rm alpine:3.25.1 echo "hola desde el contenedor"
# hola desde el contenedor
docker run --rm alpine:3.25.1 grep PRETTY_NAME /etc/os-release
# PRETTY_NAME="Alpine Linux v3.25"
```

**Verifica**: los archivos son de Alpine, pero el kernel es el tuyo. Compara las dos líneas:

```bash
uname -r
docker run --rm alpine:3.25.1 uname -r
# (en Linux y WSL2, las dos líneas son iguales)
```

En macOS serán distintas: la segunda es el kernel de la máquina virtual de Docker Desktop.

---

## Paso 5: Trabajar dentro

**Por qué**: `-i` mantiene abierta la entrada y `-t` te da una terminal. Juntas permiten usar una shell. Aquí creas un
archivo a mano para seguirle la pista después.

**Comando**:

```bash
docker run -it --name s01-shell alpine:3.25.1 sh
```

El indicador cambia a `/ #`. Escribe estas órdenes dentro del contenedor:

```sh
hostname
echo "borrador" > /note.txt
ls /
exit
```

`hostname` responde con el ID corto del contenedor. Al salir de la shell termina el proceso principal, y con él el
contenedor.

**Verifica**: está parado, pero tu archivo sigue en su capa de escritura.

```bash
docker ps -a --filter name=s01-shell --format '{{.Status}}'
# Exited (0) 5 seconds ago
docker diff s01-shell | grep note
# A /note.txt
```

`docker diff` lista lo que cambió respecto a la imagen: `A` es añadido, `C` cambiado y `D` borrado.

---

## Paso 6: Cada contenedor tiene sus archivos

**Por qué**: la imagen no cambió, así que un contenedor nuevo empieza limpio. El archivo existe solo en el contenedor
en el que lo escribiste. `docker cp` lo saca aunque esté parado.

**Comando**:

```bash
docker run --rm alpine:3.25.1 cat /note.txt
# cat: can't open '/note.txt': No such file or directory
docker cp s01-shell:/note.txt - | tar -xO
# borrador
```

**Verifica**: al borrar el contenedor, el archivo se va con él.

```bash
docker rm s01-shell
# s01-shell
docker cp s01-shell:/note.txt - 2>&1 | tail -1
# Error response from daemon: No such container: s01-shell
```

---

## ✅ Resultado

- [ ] Has visto a Docker descargar una imagen y sabes por qué la segunda vez no lo hace
- [ ] Encuentras un contenedor parado y lees sus logs y su código de salida
- [ ] Sabes qué diferencia hay entre `docker run` y `docker start`
- [ ] Has creado un archivo dentro de un contenedor y has visto cuándo se pierde

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `permission denied while trying to connect` | Tu usuario no puede usar el socket | [Teoría 04](../1-teoria/04-instalacion.md#usar-docker-sin-sudo) |
| `failed to connect to the docker API` | El daemon no está en marcha | `sudo systemctl start docker`, o abre Docker Desktop |
| `Conflict. The container name ... is already in use` | Quedó un contenedor de un intento anterior | `docker rm` con ese nombre, y repite |
| La terminal se queda en `/ #` | Sigues dentro del contenedor | Escribe `exit` |
| `toomanyrequests` al descargar | Docker Hub limita las descargas sin cuenta | Espera, o inicia sesión con `docker login` |

## 🧹 Limpieza

Borra solo el contenedor y la imagen de esta práctica. `alpine:3.25.1` se usa en las siguientes, así que se queda.

```bash
docker rm s01-hello
docker image rm hello-world:linux
docker ps -a --filter name=s01- --format '{{.Names}}'
# (sin salida)
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Comandos esenciales](../1-teoria/05-comandos-esenciales.md) | [Práctica 02 — Explorar imágenes](02-explorar-imagenes.md) |
