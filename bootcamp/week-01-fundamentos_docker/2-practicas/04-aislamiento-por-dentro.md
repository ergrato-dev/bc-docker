# Práctica 04 — Aislamiento por dentro

> Un contenedor es un proceso con una vista recortada del sistema. Aquí pones dos contenedores iguales uno al lado
> del otro y compruebas, dato a dato, qué ve cada uno, qué no ve y qué pasa cuando pide más memoria de la que le
> diste.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Ver el mismo proceso con dos números: el de dentro y el de fuera
- Comprobar que hostname, archivos y red son de cada contenedor
- Comparar los namespaces de dos contenedores y encontrar el que comparten
- Leer un límite de memoria en su cgroup y ver al kernel aplicarlo

## 📋 Antes de empezar

- [Práctica 03](03-ciclo-basico-con-nginx.md) terminada y [teoría 02](../1-teoria/02-docker-vs-vm.md) leída
- Tu instalación usa cgroups v2:

```bash
docker info --format 'cgroup v{{.CgroupVersion}}'
# cgroup v2
```

Crea los dos contenedores. El segundo lleva límites; el primero, ninguno:

```bash
docker run -d --name s01-a --hostname lab-a alpine:3.25.1 sleep 3600
docker run -d --name s01-b --memory 64m --memory-swap 64m --cpus 0.5 alpine:3.25.1 sleep 3600
docker ps --filter name=s01- --format '{{.Names}}' | sort
# s01-a
# s01-b
```

---

## Paso 1: Un proceso, dos números

**Por qué**: el namespace `pid` da a cada contenedor su propia numeración. Dentro, `sleep` es el PID 1. Fuera es un
proceso más, con otro número.

**Comando**:

```bash
docker exec s01-a ps
# PID   USER     TIME  COMMAND
#     1 root      0:00 sleep 3600
#     7 root      0:00 ps
docker inspect s01-a --format '{{.State.Pid}}'
# 482821
```

No aparece ningún proceso de tu equipo, ni los de `s01-b`. El segundo número es el PID visto desde el host; el tuyo
será otro.

**Verifica**: búscalo desde fuera. `--pid=host` arranca un contenedor que comparte la numeración del host, y funciona
igual en Linux y en Docker Desktop:

```bash
docker run --rm --pid=host alpine:3.25.1 ps -o pid,args | grep "^ *$(docker inspect s01-a --format '{{.State.Pid}}') "
# 482821 sleep 3600
```

> ⚠️ `--pid=host` quita a propósito ese aislamiento. Úsalo solo para mirar, como aquí.

---

## Paso 2: Hostname y archivos

**Por qué**: el namespace `uts` separa el nombre del equipo y el `mnt`, los sistemas de archivos. Si no das
`--hostname`, Docker usa el ID corto.

**Comando**:

```bash
docker exec s01-a hostname
# lab-a
docker exec s01-b hostname
# ac7da375e808
docker exec s01-a sh -c 'echo secreto > /tmp/only-a.txt; ls /tmp'
# only-a.txt
docker exec s01-b ls /tmp
# (sin salida)
```

**Verifica**: el contenedor tampoco ve tus archivos. Su `/home` está vacío, aunque el de tu equipo tenga tu carpeta.

```bash
docker exec s01-a ls /home | wc -l
# 0
```

---

## Paso 3: Cada uno con su red

**Por qué**: con el namespace `net`, cada contenedor tiene su interfaz y su IP. Por eso dos servidores web pueden
escuchar los dos en el puerto 80 sin chocar: son dos puertos 80 distintos.

**Comando**:

```bash
docker exec s01-a ip -4 addr show eth0 | grep inet
#     inet 172.17.0.2/16 brd 172.17.255.255 scope global eth0
docker exec s01-b ip -4 addr show eth0 | grep inet
#     inet 172.17.0.3/16 brd 172.17.255.255 scope global eth0
```

**Verifica**: dentro de cada contenedor, `127.0.0.1` es él mismo, no tu equipo. Lo necesitarás en el proyecto.

```bash
docker exec s01-a cat /etc/hosts | grep lab-a
# 172.17.0.2	lab-a
```

---

## Paso 4: Comparar los namespaces

**Por qué**: el kernel identifica cada namespace con un número, visible en `/proc/<pid>/ns`. Si dos procesos muestran el
mismo número, comparten esa vista. Aquí buscas la excepción.

**Comando**:

```bash
for ns in pid uts mnt net user; do
  echo "$ns  a=$(docker exec s01-a readlink /proc/self/ns/$ns)  b=$(docker exec s01-b readlink /proc/self/ns/$ns)"
done
# pid  a=pid:[4026533782]  b=pid:[4026533850]
# uts  a=uts:[4026533780]  b=uts:[4026533848]
# mnt  a=mnt:[4026533779]  b=mnt:[4026533847]
# net  a=net:[4026533784]  b=net:[4026533852]
# user  a=user:[4026531837]  b=user:[4026531837]
```

Los números cambian en cada equipo. Lo que se repite es el patrón: todos distintos menos `user`.

**Verifica**: ese namespace compartido es, además, el del host. `--userns=host` pide de forma explícita usar el suyo:

```bash
A=$(docker exec s01-a readlink /proc/self/ns/user)
HOST=$(docker run --rm --userns=host alpine:3.25.1 readlink /proc/self/ns/user)
[ "$A" = "$HOST" ] && echo "mismo namespace de usuarios que el host"
# mismo namespace de usuarios que el host
docker exec s01-a id -u
# 0
```

Junta las dos salidas: el contenedor corre como usuario 0 y ese 0 es el del host. Por eso las imágenes que construyas
desde la semana 02 llevarán un usuario sin privilegios.

---

## Paso 5: Ser root no basta

**Por qué**: aun siendo el usuario 0, Docker le quita al proceso casi todos los privilegios especiales de root. Por eso
no puede cambiar el reloj del equipo ni su propio hostname.

**Comando**:

```bash
docker exec s01-a hostname otra
# hostname: sethostname: Operation not permitted
docker exec s01-a date -s 2020-01-01
# date: can't set date: Operation not permitted
```

**Verifica**:

```bash
docker exec s01-a hostname
# lab-a
```

---

## Paso 6: Leer los límites

**Por qué**: un límite de Docker acaba escrito en un archivo del cgroup. Leerlo es la forma segura de saber cuánta memoria
tienes; `free` enseña la del equipo.

**Comando**:

```bash
docker exec s01-a cat /sys/fs/cgroup/memory.max
# max
docker exec s01-b cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/cpu.max
# 67108864
# 50000 100000
```

67108864 bytes son 64 MiB. La segunda línea significa 50 000 microsegundos de CPU por cada 100 000: media CPU.

**Verifica**: `docker stats` enseña el mismo límite, y en `s01-a`, que no tiene ninguno, la memoria total del equipo.

```bash
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' s01-a s01-b
# s01-a 976KiB / 15.62GiB
# s01-b 616KiB / 64MiB
docker exec s01-b free -m | grep Mem | awk '{print $2 " MB en total, según free"}'
# 15994 MB en total, según free
```

---

## Paso 7: Pasarse del límite

**Por qué**: `tail /dev/zero` acumula en memoria una línea que nunca termina. Al llegar a 64 MiB, el kernel mata al
proceso. Es el **OOM killer**, y deja un código 137.

> ⚠️ Ejecútalo solo en `s01-b`. En `s01-a`, sin límite, intentaría usar toda la memoria de tu equipo.

**Comando**:

```bash
docker exec s01-b tail /dev/zero
echo "código $?"
# código 137
```

**Verifica**: el cgroup lleva la cuenta, y el contenedor sigue vivo porque el kernel eligió matar a `tail`, no a su
proceso principal.

```bash
docker exec s01-b grep oom_kill /sys/fs/cgroup/memory.events
# oom_kill 1
docker ps --filter name=s01-b --format '{{.Names}} {{.Status}}'
# s01-b Up 2 minutes
```

---

## ✅ Resultado

- [ ] Has encontrado el mismo proceso dentro y fuera, con dos números distintos
- [ ] Sabes nombrar el namespace responsable de cada diferencia que has visto
- [ ] Sabes cuál se comparte con el host y por qué importa
- [ ] Has leído un límite de memoria en su archivo y sabes por qué `free` no lo enseña
- [ ] Has visto un proceso morir por memoria y reconoces el 137

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `cat: can't open '/sys/fs/cgroup/memory.max'` | Tu equipo usa cgroups v1 | Actualiza la distribución o usa `docker stats` para el paso 6 |
| `container ... is not running` | Pasó la hora del `sleep 3600` | `docker start s01-a s01-b` |
| El paso 7 tarda mucho y no muere | El contenedor tiene swap: faltó `--memory-swap 64m` | `Ctrl+C`, borra `s01-b` y créalo con las dos opciones |
| `Your kernel does not support swap limit capabilities` | El host no contabiliza el swap | Es un aviso; el límite de memoria se aplica igual |

## 🧹 Limpieza

```bash
docker rm -f s01-a s01-b
# s01-a
# s01-b
docker ps -a --filter name=s01- --format '{{.Names}}'
# (sin salida)
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 03 — Ciclo básico con nginx](03-ciclo-basico-con-nginx.md) | [Práctica 05 — Diagnosticar contenedores](05-diagnosticar-contenedores.md) |
