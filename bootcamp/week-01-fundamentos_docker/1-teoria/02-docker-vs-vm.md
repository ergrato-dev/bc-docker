# Contenedor frente a máquina virtual

> Los dos separan programas que comparten un mismo equipo, pero cortan por sitios distintos. Una máquina
> virtual simula el hardware y arranca su propio kernel. Un contenedor es un proceso de tu Linux al que
> el kernel le enseña solo una parte del sistema.

![Una máquina virtual lleva su propio kernel sobre un hipervisor; los contenedores comparten el kernel del host y se separan con namespaces y cgroups](../0-assets/01-contenedor-vs-vm.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Explicar qué comparte y qué no comparte un contenedor con su host
- Decir qué aísla cada namespace y qué limita un cgroup
- Predecir qué ve un proceso dentro de un contenedor: PID, hostname, archivos y red
- Elegir entre contenedor y máquina virtual con un motivo concreto

## 1. Qué problema resuelve

Quieres ejecutar varios programas en el mismo servidor sin que se molesten. Que no vean los archivos del
otro, que no choquen por un puerto y que uno no se quede con toda la memoria.

La respuesta clásica es la **máquina virtual**: un hipervisor simula un equipo completo y dentro instalas un
sistema operativo entero. El aislamiento es muy bueno. El precio es que cada máquina arranca su kernel,
reserva su memoria y ocupa el disco de un sistema completo, aunque solo ejecute un programa pequeño.

El **contenedor** parte de otra observación: el kernel de Linux ya sabe ejecutar muchos procesos a la vez.
Si además puede enseñarle a cada uno una vista distinta del sistema y limitar lo que consume, no hace falta
otro kernel.

## 2. Cómo funciona

### Kernel y espacio de usuario

Un sistema Linux tiene dos partes:

- El **kernel** controla el hardware, reparte CPU y memoria, y decide qué puede hacer cada proceso.
- El **espacio de usuario** es todo lo demás: la shell, las bibliotecas, los programas, `/etc`.

Las distribuciones se diferencian sobre todo en el espacio de usuario. Una imagen contiene **solo** esa
parte. Por eso un contenedor de Alpine corre en un host con Ubuntu: usa los archivos de Alpine con el
kernel del host.

```bash
uname -r
# 6.18.33.2-microsoft-standard-WSL2
docker run --rm alpine:3.25.1 uname -r
# 6.18.33.2-microsoft-standard-WSL2
```

El valor será otro en tu equipo; lo que importa es que las dos líneas coinciden. En Docker Desktop, `uname`
en macOS o PowerShell da otra cosa, porque ahí los contenedores corren en una máquina virtual Linux que
Docker administra por ti.

### Namespaces: qué ve un proceso

Un **namespace** es una vista privada de un recurso del kernel. Docker crea un juego nuevo para cada
contenedor:

| Namespace | Qué separa | Qué notas dentro |
|---|---|---|
| `pid` | La numeración de procesos | Tu programa es el PID 1 y no ves los procesos del host |
| `uts` | El nombre del equipo | Cada contenedor tiene su hostname |
| `mnt` | Los puntos de montaje | La raíz `/` es la de la imagen |
| `net` | Interfaces, IP, puertos | Dos contenedores pueden escuchar en el 80 sin chocar |
| `ipc` | Memoria compartida y semáforos | No interfieres con la de otros |
| `cgroup` | La vista del árbol de cgroups | Ves tus límites como si fueran la raíz |

Hay uno más, `user`, que traduce identificadores de usuario. **Docker no lo activa por defecto**, y tiene
una consecuencia importante: el `root` de dentro del contenedor es el mismo usuario 0 que el `root` del
host. Lo que lo contiene son los otros namespaces y una lista reducida de privilegios, no una identidad
distinta. En la [práctica 04](../2-practicas/04-aislamiento-por-dentro.md) lo compruebas tú.

El proceso no está «dentro» de ninguna caja. Desde el host se ve en la lista de procesos como cualquier
otro, con otro número. Un mismo proceso, dos numeraciones.

### Cgroups: cuánto gasta un proceso

Un namespace limita lo que un proceso **ve**. Un **cgroup** (control group) limita lo que **consume**:
memoria, CPU, número de procesos. Son mecanismos independientes, y hacen falta los dos: un proceso que no
ve a los demás todavía puede dejarlos sin memoria.

| Opción de `docker run` | Archivo del cgroup | Efecto al llegar al límite |
|---|---|---|
| `--memory 64m` | `memory.max` | El kernel mata un proceso del contenedor (OOM) |
| `--cpus 0.5` | `cpu.max` | El proceso va más lento, no muere |
| `--pids-limit 50` | `pids.max` | No se pueden crear más procesos |

Dos detalles que evitan sustos:

- **Sin opciones no hay límite.** Un contenedor puede usar toda la memoria del equipo.
- **Con solo `--memory`, el contenedor puede usar además otro tanto de swap**, si el host tiene swap. Para
  que el límite sea estricto, pon `--memory-swap` con el mismo valor.

### Capas y sistema de archivos

La raíz que ve el contenedor se monta con **OverlayFS**: las capas de la imagen, de solo lectura, y encima
una capa de escritura propia. Cien contenedores de la misma imagen comparten las mismas capas en disco y
solo ocupan de más lo que cada uno escribe. Por eso crear un contenedor es rápido: no se copia nada.

### Qué falta entre los dos mundos

| | Máquina virtual | Contenedor |
|---|---|---|
| Kernel | Propio | El del host |
| Qué arranca | Un sistema operativo completo | Un proceso |
| Memoria | La que reservas para el sistema invitado | La que usa el proceso |
| Sistema invitado | Cualquiera: Windows, Linux, BSD | El mismo tipo de kernel que el host |
| Frontera de aislamiento | El hipervisor | El kernel, compartido por todos |
| Un fallo grave del kernel | Afecta a esa máquina virtual | Afecta a todo el host |

La penúltima fila es la más importante para decidir. En un contenedor, un fallo de seguridad del kernel
puede permitir salir al host. En una máquina virtual, el atacante tendría que romper además el hipervisor.

## 3. Cómo se usa

### Mirar un namespace

El hostname y la lista de procesos cambian dentro del contenedor:

```bash
docker run --rm --hostname lab alpine:3.25.1 sh -c 'hostname; ps'
# lab
# PID   USER     TIME  COMMAND
#     1 root      0:00 ps
```

### Mirar un cgroup

El límite de memoria es un archivo que el propio contenedor puede leer. 64 MiB son 67108864 bytes:

```bash
docker run --rm alpine:3.25.1 cat /sys/fs/cgroup/memory.max
# max
docker run --rm --memory 64m alpine:3.25.1 cat /sys/fs/cgroup/memory.max
# 67108864
```

`max` significa «sin límite». Las rutas son las de cgroups v2, la versión que usan las distribuciones
actuales. Compruébala con `docker info --format '{{.CgroupVersion}}'`.

Hay una trampa clásica: `free` dentro del contenedor muestra la memoria **del host**, no tu límite, porque
lee `/proc/meminfo`, que ningún namespace separa. Un programa que calcule su caché a partir de ese dato
pedirá demasiado y el kernel lo matará.

### Elegir

| Situación | Elección | Motivo |
|---|---|---|
| Ejecutar tu API y su base de datos en desarrollo | Contenedores | Arranque inmediato y desechable |
| Probar un programa de Windows en un servidor Linux | Máquina virtual | Necesita otro kernel |
| Ejecutar código que envían desconocidos | Máquina virtual | La frontera debe ser más fuerte que un kernel compartido |
| Veinte copias de un mismo servicio web | Contenedores | Comparten capas y kernel |
| Probar un módulo del kernel | Máquina virtual | Un error tumbaría el host |

No son excluyentes. Lo habitual en la nube es alquilar una máquina virtual y ejecutar contenedores dentro:
la primera separa a los clientes entre sí y los segundos separan tus servicios. Docker Desktop hace lo
mismo en tu portátil.

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Llamar «máquina virtual ligera» a un contenedor | Lleva a esperar otro kernel, servicios de arranque y una frontera que no existen | «Un proceso con vista y consumo restringidos» |
| No poner límite de memoria en un equipo compartido | Un solo contenedor puede dejar sin memoria a todos | `--memory` y `--memory-swap` con un valor medido |
| Dimensionar un programa con lo que dice `free` | Muestra la memoria del host | Lee `/sys/fs/cgroup/memory.max` |
| ❌ Usar `--privileged` para que «deje de dar problemas» | Quita casi todas las barreras: el contenedor puede tomar el control del host | Averigua qué permiso falta y concede solo ese (semana 11) |

## ✅ Checklist de Verificación

- [ ] Sé explicar por qué un contenedor de Alpine corre sobre un kernel de Ubuntu
- [ ] Sé decir qué namespace hace que mi programa sea el PID 1
- [ ] Sé la diferencia entre lo que hace un namespace y lo que hace un cgroup
- [ ] Sé qué pasa al superar el límite de memoria y qué pasa al superar el de CPU
- [ ] Sé por qué el `root` del contenedor merece cuidado
- [ ] Sé dar un caso en el que elegiría una máquina virtual y defenderlo

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Qué problema resuelven los contenedores](01-introduccion-contenedores.md) | [Arquitectura de Docker](03-arquitectura-docker.md) |
