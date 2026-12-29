# 📖 Glosario — Semana 03

Los términos nuevos, en orden alfabético. BuildKit, caché de build, contexto y multi-stage están en el
[glosario de la semana 02](../../week-02-imagenes_docker/5-glosario/README.md); índice y manifiesto, en el de la
[semana 01](../../week-01-fundamentos_docker/5-glosario/README.md).

## A

**Agente SSH**: programa que guarda tus claves y firma por ti. `--mount=type=ssh` lo presta a un `RUN` sin entregar la clave.

**amd64**: arquitectura de los procesadores de Intel y AMD. También se llama x86_64.

**arm64**: arquitectura de los Mac con chip de Apple, las Raspberry Pi y muchos servidores en la nube. También se llama aarch64.

## B

**Bake**: comando de buildx que construye lo que describe un archivo: `docker buildx bake`.

**binfmt_misc**: función del kernel de Linux que elige un intérprete según el tipo de ejecutable. Es lo que permite emular otra arquitectura.

**Build checks**: reglas que BuildKit aplica al Dockerfile. `docker build --check` las ejecuta sin construir.

**Builder**: una instancia de BuildKit con su propia caché.

**BUILDPLATFORM**: argumento con la plataforma de la máquina que construye.

**buildx**: plugin de la CLI que habla con BuildKit. `docker build` lo usa por debajo.

## C

**Cache mount**: carpeta persistente que se monta durante un `RUN`. No forma parte de la imagen.

**Caché externa**: capas de build guardadas fuera del builder, en una carpeta o en un registro, para que otro las importe.

**Compilación cruzada**: generar en una arquitectura un programa para otra.

## D

**Directiva**: comentario especial al principio del Dockerfile que BuildKit interpreta, como `# check=error=true`.

**Driver**: la forma en que corre un builder: `docker`, `docker-container`, `kubernetes` o `remote`.

## E

**Emulación**: ejecutar programas de otra arquitectura traduciendo sus instrucciones. No toca el Dockerfile, y es lenta para compilar.

**exec format error**: error del kernel al ejecutar un programa de otra arquitectura.

## G

**Grafo de build**: los pasos del Dockerfile con sus dependencias. BuildKit ejecuta a la vez los que no dependen entre sí y omite los que nadie necesita.

**Group**: lista de targets de bake. `default` es el que se construye si no se indica otro.

## H

**hadolint**: linter de Dockerfile que revisa además el shell de cada `RUN`.

**HCL**: lenguaje de configuración en el que se escribe `docker-bake.hcl`.

**Herencia**: campos que un target de bake recibe de otro con `inherits`.

**HMAC**: huella de un mensaje calculada con una clave. Quien tiene la clave puede comprobar que es auténtica.

## L

**Linter**: programa que revisa cómo está escrito un archivo sin ejecutarlo.

## M

**Matrix**: campo de bake que genera un target por cada valor de una lista.

**mode=max**: al exportar la caché, incluye las etapas intermedias. En la procedencia, incluye los argumentos de build.

## P

**pipefail**: opción del shell que hace fallar una tubería si falla cualquiera de sus comandos.

**Plataforma**: sistema operativo y arquitectura, como `linux/arm64`.

**Procedencia**: documento que acompaña a una imagen y dice cómo se construyó. Aparece en el índice como `unknown/unknown`.

## Q

**QEMU**: emulador que traduce instrucciones de una arquitectura a otra.

## R

**Registro de builds**: historial que guarda BuildKit de cada build: salida, argumentos y resultado. Se consulta con `docker buildx history`.

## S

**Secreto de build**: dato que se monta durante un `RUN` y no queda en ninguna capa.

**sharing**: opción de un cache mount que decide qué pasa si dos pasos lo usan a la vez.

## T

**Target**: en bake, la descripción de un build. En `docker build --target`, la etapa hasta la que se construye.

**TARGETARCH**: argumento con la arquitectura del destino. Hay que declararlo con `ARG` en la etapa que lo usa.

## V

**Variable de bake**: valor del archivo de bake que se puede cambiar con una variable de entorno. No llega al Dockerfile si no se pasa en `args`.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Webgrafía](../4-recursos/webgrafia/README.md) | [Índice del bootcamp](../../README.md) |
