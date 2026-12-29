# Arquitectura de Docker

> El comando `docker` no crea contenedores: manda una petición a un servicio, que la reparte entre otras
> piezas. Saber qué pieza hace qué te dice dónde mirar cuando algo falla.

![docker run viaja de la CLI a dockerd, de ahí a containerd y a runc, que crea el proceso; las imágenes llegan desde el registro](../0-assets/02-arquitectura-docker.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Describir el camino de un `docker run` desde tu terminal hasta el proceso
- Decir qué hace cada pieza: CLI, dockerd, containerd, shim y runc
- Leer el nombre completo de una imagen: registro, repositorio, etiqueta y digest
- Explicar para qué sirven los estándares OCI
- Reconocer por el mensaje de error qué pieza falló

## 1. Qué problema resuelve

Escribes `docker ps` y la terminal responde:

```
failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct
and if the daemon is running
```

Si piensas que «Docker» es un solo programa, no sabes por dónde empezar: el comando existe y se ejecuta.
Si sabes que hay un cliente y un servicio, la lectura es directa: el cliente funciona y no encuentra al
servicio. O está parado, o no tienes permiso, o buscas en el sitio equivocado.

La separación también explica cosas útiles. Puedes manejar desde tu portátil el Docker de un servidor. Y
una imagen construida con Docker funciona en otras herramientas, porque las piezas hablan un formato común.

## 2. Cómo funciona

### Las piezas

| Pieza | Qué es | De qué se encarga |
|---|---|---|
| `docker` | La CLI, un programa que ejecutas y termina | Traduce lo que escribes a peticiones de la API |
| `dockerd` | El daemon, un servicio siempre en marcha | Atiende la API; administra redes, volúmenes, logs y nombres |
| `containerd` | Otro servicio | Descarga y guarda imágenes, y supervisa la vida de los contenedores |
| `containerd-shim` | Un proceso pequeño por contenedor | Sostiene su entrada y salida, y recoge su código de salida |
| `runc` | Un programa que se ejecuta y termina | Pide al kernel los namespaces y cgroups, y lanza tu proceso |

`runc` no se queda en marcha: crea el contenedor y se va. El que se queda junto a tu proceso es el shim.

### El camino de un docker run

1. La **CLI** convierte `docker run nginx:1.30.9-alpine` en llamadas a la API y las envía por un socket Unix,
   `/var/run/docker.sock`.
2. **dockerd** busca la imagen en el almacén local. Si no está, pide su descarga al **registro**.
3. **dockerd** prepara lo que rodea al contenedor: nombre, red, puertos publicados, volúmenes.
4. **containerd** prepara la capa de escritura y arranca un **shim**.
5. El shim llama a **runc**, que crea namespaces y cgroups y ejecuta el programa de la imagen.
6. La salida del programa vuelve por el shim hasta dockerd, que la guarda (es lo que lee `docker logs`) y la
   envía a tu terminal si no usaste `-d`.

El mensaje de `hello-world`, que leerás en la práctica 01, resume este mismo recorrido.

### Leer un error por capas

Cada pieza envuelve el error de la siguiente, así que la causa está **al final** de la línea:

```
Error response from daemon: failed to create task for container: failed to create shim task:
OCI runtime create failed: runc create failed: unable to start container process: error during
container init: exec: "sleeep": executable file not found in $PATH
```

dockerd, el shim y runc solo están diciendo «me falló el de abajo». La causa es `sleeep`, un programa que no
existe en la imagen.

### El registro y los nombres

Un **registro** es un servidor que guarda imágenes. Docker Hub es el que se usa si no dices otro. El nombre
completo de una imagen tiene cuatro partes, y Docker completa las que omites:

| Escribes | Docker entiende |
|---|---|
| `nginx:1.30.9-alpine` | `docker.io/library/nginx:1.30.9-alpine` |
| `axllent/mailpit:v1.35.1` | `docker.io/axllent/mailpit:v1.35.1` |
| `ghcr.io/astral-sh/uv:0.14.0` | Tal cual: el nombre ya trae el registro |
| `nginx` | ❌ `docker.io/library/nginx:latest` |

`library` es el espacio de las **imágenes oficiales** de Docker Hub, revisadas por un equipo dedicado. En
`usuario/imagen` la publica cualquiera con una cuenta: mira quién es antes de usarla.

La última fila es la que duele. `latest` no significa «la más reciente»: es la etiqueta que Docker pone
cuando no escribes ninguna, y apunta a lo que el autor haya decidido.

### Etiqueta y digest

- Una **etiqueta** es un nombre que se puede mover. `nginx:1.30.9-alpine` puede apuntar mañana a otra
  construcción con parches de seguridad.
- Un **digest** es el `sha256` del contenido. Si cambia un byte, el digest es otro. No se puede mover.

![Una etiqueta es un puntero que se puede mover; un digest identifica siempre el mismo contenido](../0-assets/04-etiqueta-y-digest.svg)

La etiqueta sirve para personas; el digest, para garantizar que dos equipos usan exactamente lo mismo. Lo
trabajas en la [práctica 02](../2-practicas/02-explorar-imagenes.md).

### Los estándares OCI

La **Open Container Initiative** publica tres especificaciones para que las herramientas se entiendan:

| Especificación | Qué define | Quién la cumple aquí |
|---|---|---|
| Image | El formato de una imagen: capas, configuración, manifiesto e índice | Lo que descargas de Docker Hub |
| Runtime | Cómo se describe y se arranca un contenedor | `runc` |
| Distribution | La API de un registro | Docker Hub, GHCR y el registro que montarás en la semana 10 |

La consecuencia práctica: lo que construyes con Docker lo ejecutan Podman o Kubernetes sin convertir nada.

### El almacén de imágenes

Desde Docker Engine 29, una instalación nueva guarda las imágenes en el **almacén de containerd**. Una
instalación actualizada desde una versión anterior conserva el almacén antiguo (`overlay2`) hasta que lo
cambies.

En el día a día los comandos son los mismos. Notas tres diferencias:

- `docker image ls` separa **DISK USAGE** (lo que ocupa en tu disco) de **CONTENT SIZE** (el tamaño
  comprimido que se descargó). El almacén conserva las dos formas, así que ocupa más que el antiguo.
- El ID de la imagen es el principio de su digest.
- Puede guardar imágenes de varias arquitecturas a la vez.

## 3. Cómo se usa

### Ver cliente y servidor por separado

`docker version` pregunta a los dos. Si solo aparece la parte `Client`, el problema está en el daemon:

```bash
docker version --format 'cliente {{.Client.Version}}, servidor {{.Server.Version}}'
# cliente 29.10.2, servidor 29.10.2
docker version --format '{{range .Server.Components}}{{.Name}} {{.Version}}{{println}}{{end}}'
# Engine 29.10.2
# containerd v2.4.3
# runc 1.5.3
# docker-init 0.19.0
```

### Saber qué almacén usas

```bash
docker info --format '{{.Driver}} {{.DriverStatus}}'
# overlayfs [[driver-type io.containerd.snapshotter.v1]]
```

Si lees `io.containerd.snapshotter.v1`, es el almacén de containerd. Si lees `overlay2`, es el antiguo.
Las prácticas funcionan con los dos, aunque algún tamaño o ID se verá distinto.

### Hablar con la API sin la CLI

La CLI no tiene ningún privilegio: cualquier programa que pueda escribir en el socket puede pedir lo mismo.

```bash
curl -s --unix-socket /var/run/docker.sock http://localhost/version | jq -r '.Version, .ApiVersion'
# 29.10.2
# 1.57
```

> ⚠️ Por eso el socket es tan delicado. Quien puede usarlo puede crear un contenedor que monte el disco
> completo del host. Dar acceso a `docker.sock` equivale a dar root, también si lo montas con `:ro`: el
> modo de solo lectura protege el archivo, no lo que se pide a través de él.

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Reinstalar Docker ante «cannot connect» | El cliente funciona; el daemon está parado o sin permiso | `docker version` y después `systemctl status docker` |
| Leer solo el principio de un error largo | Las primeras capas repiten que falló la siguiente | Empieza por el final de la línea |
| ❌ Usar una imagen sin etiqueta, que equivale a `nginx:latest` | Mañana puede ser otra versión y nadie sabrá cuál tenías | Versión exacta: `nginx:1.30.9-alpine` |
| Montar `docker.sock` en un contenedor porque un tutorial lo pide | Ese contenedor pasa a controlar el host | Pregunta primero para qué lo necesita |

## ✅ Checklist de Verificación

- [ ] Sé contar el camino de un `docker run` nombrando las cinco piezas
- [ ] Sé qué pieza sigue viva junto a mi proceso y cuál termina enseguida
- [ ] Sé encontrar la causa en un error de varias capas
- [ ] Sé completar el nombre `redis:8.12.2-alpine` con su registro y su espacio
- [ ] Sé la diferencia entre etiqueta y digest
- [ ] Sé qué ganan las herramientas con los estándares OCI
- [ ] Sé qué almacén de imágenes usa mi instalación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Contenedor frente a máquina virtual](02-docker-vs-vm.md) | [Instalación](04-instalacion.md) |
