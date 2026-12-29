# Instalación en Linux, WSL2 y macOS

> Docker necesita un kernel de Linux. En Linux ya lo tienes; en Windows y macOS alguien tiene que poner uno.
> Elegir la forma de instalarlo consiste en decidir quién lo pone y quién lo administra.

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Elegir entre Docker Engine y Docker Desktop según tu sistema
- Instalar una versión concreta de Docker Engine desde el repositorio oficial
- Explicar qué ganas y qué arriesgas al entrar en el grupo `docker`
- Diagnosticar los dos errores de conexión más comunes: daemon parado y permiso denegado

## 1. Qué problema resuelve

Hay varias formas de instalar Docker y muchas guías antiguas. Las tres equivocaciones habituales son:

- Instalar el paquete de la distribución (`docker.io`) y otro del repositorio de Docker, y acabar con dos
  daemons o con versiones mezcladas.
- Tener en Windows un Docker Desktop **y** un Docker Engine dentro de WSL, y no saber a cuál le hablas.
- Copiar `sudo` delante de cada comando, o quitarlo sin saber qué permiso se está dando.

Este archivo te deja con una sola instalación, una versión conocida y los permisos entendidos.

## 2. Cómo funciona

### Engine y Desktop

| | Docker Engine | Docker Desktop |
|---|---|---|
| Qué es | El daemon y la CLI, como servicio de Linux | Una aplicación con interfaz que administra una máquina virtual Linux |
| Dónde corre | Linux, y Linux dentro de WSL2 | Windows, macOS y Linux |
| Kernel | El de tu sistema (en WSL2, el de WSL2) | El de su máquina virtual |
| Licencia | Código abierto, gratis | Gratis para uso personal, educación y empresas pequeñas; revisa sus [condiciones](https://docs.docker.com/subscription-billing/desktop-license/) |
| Compose y buildx | Plugins que instalas a la vez | Incluidos |

### Qué elegir

| Tu sistema | Opción recomendada | Alternativa |
|---|---|---|
| Ubuntu, Debian, Fedora | Docker Engine | — |
| Windows 11 | WSL2 con Ubuntu y Docker Engine dentro | Docker Desktop con el motor WSL2 |
| macOS | Docker Desktop | — |

En Windows valen las dos, pero **una sola a la vez**. Docker Engine dentro de WSL2 se comporta igual que en
un servidor Linux, que es donde acabarán tus contenedores. Docker Desktop es más cómodo si prefieres una
interfaz.

### El socket y los permisos

La CLI habla con el daemon por el archivo `/var/run/docker.sock`:

```bash
ls -l /var/run/docker.sock
# srw-rw---- 1 root docker 0 Dec 28 21:44 /var/run/docker.sock
```

Léelo de izquierda a derecha: el dueño, `root`, puede leer y escribir; el grupo `docker`, también; el
resto, nada. Por eso recién instalado solo funciona con `sudo`. Hay dos caminos:

1. Seguir con `sudo docker`: cada uso pide elevar privilegios.
2. Añadir tu usuario al grupo `docker`: cómodo, y con un riesgo que debes conocer.

> ⚠️ **Pertenecer al grupo `docker` equivale a ser root en el equipo.** El daemon corre como root y hace lo
> que le pidas. Entre otras cosas, puede montar cualquier carpeta del host dentro de un contenedor en el que
> tú eres root. Cualquier programa que ejecutes con tu usuario hereda ese poder, también una extensión del
> editor o un script descargado. Es aceptable en tu equipo de trabajo; no lo es en un servidor compartido.

Existe una tercera vía, el [modo rootless](https://docs.docker.com/engine/security/rootless/), en el que el
propio daemon corre sin root. Tiene limitaciones y lo verás en la semana 11.

## 3. Cómo se usa

### Ubuntu, también dentro de WSL2

Si vas a usar WSL2, haz primero el apartado siguiente y vuelve aquí.

**1. Quita paquetes que puedan chocar.** Si no tienes ninguno, `apt` te lo dice y no pasa nada:

```bash
sudo apt remove $(dpkg --get-selections docker.io docker-{compose,compose-v2,doc,buildx} \
  podman-docker containerd runc 2>/dev/null | cut -f1)
```

**2. Añade el repositorio oficial**, con la clave que firma sus paquetes:

```bash
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
```

**3. Mira qué versiones hay e instala una concreta.** En Ubuntu 24.04:

```bash
apt list --all-versions docker-ce 2>/dev/null | grep 29.10.2
# docker-ce/noble 5:29.10.2-1~ubuntu.24.04~noble amd64
VERSION_STRING=5:29.10.2-1~ubuntu.24.04~noble
sudo apt install docker-ce=$VERSION_STRING docker-ce-cli=$VERSION_STRING \
  containerd.io docker-{buildx,compose}-plugin
```

La shell expande `docker-{buildx,compose}-plugin` a los dos nombres de paquete.

En otra versión de Ubuntu cambia el final de la cadena: copia la que te muestre `apt list`.

**4. Comprueba el servicio** antes de tocar permisos:

```bash
systemctl is-active docker
# active
sudo docker run --rm hello-world:linux | head -2
#
# Hello from Docker!
```

Para Debian y Fedora cambia el repositorio, no la idea:
[guía de Debian](https://docs.docker.com/engine/install/debian/) y
[guía de Fedora](https://docs.docker.com/engine/install/fedora/).

### Usar Docker sin sudo

Si aceptas el riesgo explicado arriba, añade **solo tu usuario**:

```bash
sudo usermod -aG docker "$USER"
```

Los grupos se leen al iniciar sesión, así que cierra la sesión y vuelve a entrar. En WSL2, ejecuta
`wsl --shutdown` desde PowerShell y abre la terminal de nuevo; eso apaga todas tus distribuciones, así que
guarda antes lo que tengas abierto. Después:

```bash
id -nG | tr ' ' '\n' | grep -x docker
# docker
docker run --rm hello-world:linux | head -2
#
# Hello from Docker!
```

La letra `-a` de `-aG` importa: sin ella, `usermod` **reemplaza** tus grupos y pierdes, por ejemplo, el de
`sudo`.

### Windows con WSL2

**1.** Abre PowerShell como administrador e instala WSL2 con Ubuntu 24.04. Reinicia si te lo pide:

```powershell
wsl --install -d Ubuntu-24.04
wsl -l -v
```

La segunda orden lista tus distribuciones; la columna `VERSION` debe decir `2`.

**2.** Dentro de Ubuntu, comprueba que systemd está activo. Es quien arranca el daemon:

```bash
ps -p 1 -o comm=
# systemd
```

Si responde `init`, añade estas dos líneas a `/etc/wsl.conf` con `sudo` y ejecuta `wsl --shutdown` desde
PowerShell:

```ini
[boot]
systemd=true
```

**3.** Sigue los pasos de Ubuntu de arriba.

Guarda tus proyectos en la carpeta personal de Linux (`~/code`), no en `/mnt/c`: cruzar de un sistema de
archivos a otro es mucho más lento.

Si prefieres Docker Desktop, sáltate los pasos de Ubuntu, instala la aplicación con la
[guía oficial](https://docs.docker.com/desktop/setup/install/windows-install/) y activa tu distribución en
**Settings → Resources → WSL integration**.

### macOS

Descarga Docker Desktop de la [guía oficial](https://docs.docker.com/desktop/setup/install/mac-install/) y
elige el instalador de tu procesador: **Apple silicon** o **Intel**. Ábrelo una vez para que termine la
instalación y espera a que indique que el motor está en marcha.

El límite de memoria de su máquina virtual está en **Settings → Resources**. Es el techo de todos tus
contenedores juntos.

### Comprobar la instalación

```bash
docker version --format '{{.Client.Version}} {{.Server.Version}}'
# 29.10.2 29.10.2
docker compose version --short
# 5.8.1
docker buildx version | cut -d' ' -f2
# v0.39.1
```

El bootcamp pide Docker Engine 29 y Compose 5 como mínimo. Si salen versiones mayores, sirven.

### Cuando no conecta

| Mensaje | Qué significa | Qué hacer |
|---|---|---|
| `permission denied while trying to connect` | El daemon está, pero tu usuario no puede usar el socket | Entra en el grupo y **vuelve a iniciar sesión** |
| `failed to connect to the docker API … no such file or directory` | No hay socket: el daemon no está en marcha | `sudo systemctl start docker`, o abre Docker Desktop |
| `Error loading config file … permission denied` | Usaste `sudo docker` antes y `~/.docker` quedó de root | `sudo chown -R "$USER":"$USER" ~/.docker` |
| Ves contenedores que no son tuyos, o faltan los tuyos | Hay dos instalaciones | `docker context ls` muestra a cuál apuntas |

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| ❌ Instalar con `curl … \| sh` | Ejecutas como root algo que no has leído y no eliges versión | El repositorio oficial con una versión fija |
| ❌ `chmod 666 /var/run/docker.sock` | Cualquier usuario y programa del equipo pasa a ser root | El grupo `docker`, solo con tu usuario |
| Tener Docker Desktop y Docker Engine en la misma distribución de WSL | Dos daemons, dos listas de contenedores | Elige uno |
| ❌ Publicar la API del daemon por TCP sin TLS | Cualquiera que llegue al puerto controla el equipo | El socket local, o SSH para administrarlo a distancia |

## ✅ Checklist de Verificación

- [ ] `docker version` muestra cliente y servidor, con el servidor en 29 o superior
- [ ] `docker compose version --short` responde 5 o superior
- [ ] `docker run --rm hello-world:linux` funciona sin `sudo`, o sé por qué prefiero usar `sudo`
- [ ] Sé explicar por qué el grupo `docker` equivale a root
- [ ] Sé distinguir un daemon parado de un permiso denegado por su mensaje
- [ ] Solo tengo una instalación de Docker en mi equipo

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Arquitectura de Docker](03-arquitectura-docker.md) | [Comandos esenciales](05-comandos-esenciales.md) |
