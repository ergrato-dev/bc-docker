# 📖 Glosario — Semana 02

Los términos nuevos, en orden alfabético. Capa, digest, etiqueta, índice y manifiesto están en el
[glosario de la semana 01](../../week-01-fundamentos_docker/5-glosario/README.md).

## A

**Alpine**: distribución de Linux mínima que usa musl y el gestor de paquetes `apk`. Muy usada como imagen base.

**ARG**: variable que existe solo durante la construcción. Queda escrita en el historial de la imagen.

## B

**Base, imagen**: la imagen de la que parte la tuya con `FROM`. Heredas sus archivos y su configuración.

**BuildKit**: el motor de construcción de Docker. Interpreta el Dockerfile, gestiona la caché y ejecuta en paralelo lo que puede.

## C

**Caché de build**: resultados de pasos anteriores que se reutilizan si la instrucción y sus entradas no cambiaron.

**CMD**: programa o argumentos por defecto. Lo que escribes tras el nombre de la imagen en `docker run` lo reemplaza.

**Configuración de la imagen**: documento JSON que dice cómo arrancar: programa, variables, usuario y carpeta de trabajo.

**Contexto de build**: los archivos que la construcción puede pedir. Es la carpeta que pasas al final de `docker build`.

**Copy-on-write**: técnica que copia un archivo a la capa de escritura solo cuando se modifica.

**Corepack**: programa que instalaba pnpm y otros gestores. Node dejó de incluirlo en la versión 25.

## D

**Distroless**: imágenes con lo justo para ejecutar un programa, sin shell ni gestor de paquetes.

**.dockerignore**: archivo con las reglas que dejan fuera del contexto lo que no debe entrar. Gana la última regla que coincide.

**Dockerfile**: archivo de texto con las instrucciones para construir una imagen.

## E

**ENTRYPOINT**: programa fijo de la imagen. `CMD` le aporta los argumentos por defecto.

**ENV**: variable que existe al construir y también en el contenedor. Se lee en la configuración de la imagen.

**Etapa**: cada tramo de un Dockerfile que empieza con `FROM`.

**EXPOSE**: anota en qué puerto escucha la aplicación. No publica nada.

## F

**Forma exec**: instrucción escrita como lista JSON. Se ejecuta sin un shell por medio.

**Forma shell**: instrucción escrita como texto. Docker la envuelve en `/bin/sh -c`.

## G

**glibc**: la biblioteca de C de Debian, Ubuntu y la mayoría de distribuciones.

## H

**hadolint**: linter que revisa un Dockerfile y señala malas prácticas.

**HEALTHCHECK**: comando que Docker ejecuta dentro del contenedor para saber si responde. Solo informa; no reinicia.

## L

**LABEL**: metadato de la imagen en forma de clave y valor.

**Lista de permitidos**: `.dockerignore` que lo excluye todo y vuelve a incluir lo necesario.

**Lock, archivo de**: registro de las versiones exactas de todas las dependencias: `pnpm-lock.yaml`, `uv.lock`.

## M

**Multi-stage**: Dockerfile con varias etapas del que solo se publica la última.

**musl**: la biblioteca de C de Alpine. Un binario enlazado contra glibc no funciona con ella.

## P

**PID 1**: el primer proceso de un contenedor. Recibe las señales de `docker stop`, y el kernel ignora las que no captura.

## S

**scratch**: imagen vacía. Sirve de base a binarios que no necesitan ningún otro archivo.

**SIGKILL**: señal que termina un proceso sin que pueda evitarlo. Deja el código 137.

**SIGTERM**: señal que pide a un proceso que termine. Puede capturarla para cerrar en orden.

**slim**: variante de una imagen de Debian con lo mínimo, sin compiladores.

**Superficie de ataque**: todo lo que un atacante podría aprovechar. Cada herramienta que sobra en la imagen la aumenta.

## U

**USER**: usuario con el que se ejecutan los `RUN` siguientes y el proceso final.

## W

**Whiteout**: marcador que oculta un archivo de una capa inferior. El original sigue en la imagen.

**WORKDIR**: carpeta de trabajo de las instrucciones siguientes y del contenedor. Si no existe, se crea.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Webgrafía](../4-recursos/webgrafia/README.md) | [Semana 03 — BuildKit](../../week-03-buildkit/README.md) |
