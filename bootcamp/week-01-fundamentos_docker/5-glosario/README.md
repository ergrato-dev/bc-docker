# 📖 Glosario — Semana 01

Los términos de la semana, en orden alfabético.

## A

**Almacén de imágenes** (*image store*): el lugar donde Docker guarda las imágenes en tu equipo. En instalaciones nuevas de
Docker 29 es el de containerd.

**API de Docker**: la interfaz con la que se le piden cosas al daemon. La CLI es solo uno de sus clientes.

## C

**Capa** (*layer*): un conjunto de cambios en archivos. Una imagen es una pila de capas de solo lectura.

**Capa de escritura**: la capa propia de cada contenedor, encima de las de la imagen. Desaparece al borrar el contenedor.

**Cgroup** (*control group*): mecanismo del kernel que limita y mide lo que consume un grupo de procesos.

**CLI**: el comando `docker`. Traduce lo que escribes a peticiones a la API.

**Código de salida**: el número que devuelve un proceso al terminar. Cero es éxito; 125, 126, 127, 137 y 143 tienen un
significado propio en Docker.

**containerd**: servicio que descarga y guarda imágenes, y supervisa la vida de los contenedores por encargo de dockerd.

**Contenedor**: uno o más procesos que ven el sistema de archivos de una imagen y están separados del resto del equipo.

## D

**Daemon** (*dockerd*): el servicio que atiende la API de Docker y administra contenedores, redes y volúmenes.

**Digest**: el `sha256` del contenido de una imagen. Identifica siempre lo mismo; no se puede mover.

**Docker Desktop**: aplicación para Windows, macOS y Linux que administra una máquina virtual con Docker dentro.

**Docker Engine**: el daemon y la CLI instalados directamente en Linux.

**Docker Hub**: el registro que Docker usa si el nombre de la imagen no indica otro.

## E

**Etiqueta** (*tag*): nombre legible que apunta a una imagen, como `1.30.9-alpine`. Quien la publica puede moverla.

## H

**Hipervisor**: programa que simula hardware para ejecutar máquinas virtuales.

**Host**: el equipo cuyo kernel usan los contenedores. En Docker Desktop es la máquina virtual, no tu Windows o tu macOS.

## I

**Imagen**: paquete de solo lectura con un sistema de archivos y las instrucciones para arrancar un programa.

**Imagen oficial**: imagen de Docker Hub revisada por un equipo dedicado. Su nombre no lleva usuario: `nginx`, `postgres`.

**Índice**: lista que agrupa, bajo un solo nombre, los manifiestos de una imagen para varias arquitecturas.

## K

**Kernel**: la parte del sistema operativo que controla el hardware y los procesos. Los contenedores usan el del host.

## M

**Manifiesto**: documento que enumera la configuración y las capas de una imagen para una arquitectura.

**Máquina virtual**: equipo simulado con su propio kernel y su propio sistema operativo.

## N

**Namespace**: mecanismo del kernel que da a un proceso una vista privada de un recurso: procesos, red, archivos, hostname.

## O

**OCI** (*Open Container Initiative*): organización que publica los estándares de imágenes, ejecución y registros.

**OOM killer**: parte del kernel que mata un proceso cuando se agota la memoria disponible o la de su cgroup.

**OverlayFS**: sistema de archivos que superpone varias capas y las muestra como una sola carpeta.

## P

**PID 1**: el proceso principal de un contenedor. Cuando termina, el contenedor se detiene.

**Publicar un puerto**: conectar un puerto de tu equipo con uno del contenedor mediante `-p equipo:contenedor`.

## R

**Red propia**: red que creas con `docker network create`. En ella los contenedores se encuentran por su nombre.

**Registro** (*registry*): servidor que guarda y entrega imágenes.

**Repositorio**: conjunto de versiones de una misma imagen dentro de un registro, como `library/nginx`.

**runc**: programa que crea los namespaces y cgroups, lanza el proceso del contenedor y termina.

## S

**Shim** (*containerd-shim*): proceso pequeño que acompaña a cada contenedor, sostiene su entrada y salida, y recoge su código de
salida.

**SIGKILL**: señal que termina un proceso de inmediato. El programa no puede atenderla ni guardar nada.

**SIGTERM**: señal que pide a un proceso que termine. El programa puede atenderla y cerrar con orden.

**Socket de Docker**: el archivo `/var/run/docker.sock` por el que se habla con el daemon. Poder usarlo equivale a ser root.

## V

**Volumen**: almacenamiento que administra Docker y que vive fuera de la capa de escritura del contenedor.

**Volumen anónimo**: volumen sin nombre que se crea solo, porque la imagen lo pide. `docker rm -v` lo borra con su contenedor.

## W

**WSL2**: subsistema de Windows que ejecuta un kernel de Linux real. Permite usar Docker Engine en Windows.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Webgrafía](../4-recursos/webgrafia/README.md) | [Índice del bootcamp](../../README.md) |
