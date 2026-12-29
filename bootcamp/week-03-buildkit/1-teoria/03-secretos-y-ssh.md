# Secretos y SSH de build

> A veces el build necesita una clave: para un repositorio privado, para un índice de paquetes, para firmar. BuildKit la presta durante
> un paso y la retira. Cualquier otro camino la deja escrita en algún sitio.

![El secreto se monta solo durante un RUN; ARG queda en el registro del build y COPY queda en una capa](../0-assets/03-secreto-montado.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Decir dónde queda una clave pasada por `ARG`, por `ENV` o por `COPY`
- Pasar un secreto con `--mount=type=secret`, como archivo o como variable
- Usar tu agente SSH en un `RUN` sin copiar la clave
- Explicar cómo se llevan los secretos y la caché
- Reconocer las formas de filtrar un secreto bien montado

## 1. Qué problema resuelve

En la [semana 02](../../week-02-imagenes_docker/1-teoria/03-arranque-usuario-y-salud.md) encontraste contraseñas en `docker history` y en
la configuración de una imagen. La respuesta habitual es «entonces la uso solo en la primera etapa, que no se publica». Mejora la
imagen y no resuelve el problema:

| Cómo la pasas | Dónde queda |
|---|---|
| `ENV` | En la configuración de la imagen |
| `ARG` en la etapa final | En el historial de la imagen |
| `ARG` en otra etapa | En el registro de builds de tu motor, y en la procedencia si se genera con `mode=max` |
| `COPY` y `RUN rm` | En la capa del `COPY` |
| `COPY` en otra etapa | En la caché de build, y en la caché externa si exportas con `mode=max` |

La fila del `ARG` en otra etapa se comprueba con un comando:

```bash
docker buildx history inspect | grep -A1 'BUILD ARG'
# BUILD ARG	VALUE
# SEAL_KEY	cambiame-s03
```

La **procedencia** es un documento que acompaña a la imagen y dice cómo se construyó. En `mode=max` incluye los argumentos con su valor.
Está hecha para que la lea cualquiera, así que un `ARG` secreto pasa a ser público. La procedencia se estudia en la semana 12.

## 2. Cómo funciona

### El montaje

Dos piezas con el mismo `id`. En el Dockerfile, el paso que la necesita:

```dockerfile
RUN --mount=type=secret,id=seal_key,required=true \
    python seal.py /run/secrets/seal_key 1.0.0 > seal.txt
```

En el comando, de dónde sale:

```bash
docker build --secret id=seal_key,src=seal_key.txt -t app:1 .
```

buildx entrega el contenido cuando el paso lo pide. BuildKit lo monta en memoria, en `/run/secrets/seal_key`, y lo quita al terminar.
No pasa por el contexto, así que el archivo puede y debe estar excluido en `.dockerignore`.

Dentro del `RUN` se ve así, legible solo para root:

```
-r--------    1 root     root            12 Dec 29 06:45 seal_key
```

### Las opciones

| Opción | Efecto |
|---|---|
| `id` | El nombre. Une el Dockerfile con el comando |
| `required=true` | Falla si no se pasa. Sin ella, el archivo no existe y el paso sigue como pueda |
| `env=NOMBRE` | Lo entrega como variable de entorno, solo en ese `RUN` |
| `target=/ruta` | Cambia dónde se monta |
| `uid`, `gid`, `mode` | Para leerlo sin ser root |

Pon siempre `required=true`. Sin ella, un `--secret` olvidado puede dar un build en verde con un resultado mal hecho.

### El secreto y la caché

El contenido del secreto **no cuenta** para la caché. Si contara, su huella quedaría guardada junto al paso. La consecuencia hay que
saberla:

```bash
docker build --secret id=seal_key,src=other_key.txt .
# #8 [seal 4/4] RUN --mount=type=secret,id=seal_key,required=true …
# #8 CACHED
```

Cambiaste la clave y el paso no se repitió: el resultado es el de la clave vieja. Para un token de descarga da igual, porque lo
descargado es lo mismo. Si el resultado depende de la clave, repite la etapa:

```bash
docker build --no-cache-filter seal --secret id=seal_key,src=other_key.txt .
```

En un multi-stage, nombra **todas las etapas por las que pasa el resultado**: `--no-cache-filter build,runtime`. Con solo `build` el
sello se recalcula, pero el `COPY --from=build` de la etapa final sale de la caché y la imagen conserva el viejo. Comprobado: el build
termina en verde y el sello no cambia. Ante la duda, `--no-cache`.

Por lo mismo, un paso que sale de la caché ni siquiera pide el secreto: `required=true` solo actúa cuando el paso se ejecuta.

### SSH

Para clonar un repositorio privado podrías montar tu clave como secreto. Hay algo mejor: prestar el **agente**.

```dockerfile
RUN --mount=type=ssh git clone git@github.com:mi-equipo/privado.git /src
```

```bash
docker build --ssh default .
```

El `RUN` recibe un socket con el que puede pedir firmas a tu `ssh-agent`. La clave no entra en el build en ningún momento, ni montada.
Al terminar el paso, el socket desaparece.

Antes hay que decirle a SSH qué servidor es el auténtico. Copia al Dockerfile la línea de `known_hosts` que publica tu proveedor; así
el clon falla si alguien suplanta al servidor.

## 3. Cómo se usa

### Desde una variable de entorno

En integración continua los secretos suelen llegar como variables. No hace falta escribirlos en un archivo:

```bash
SEAL_KEY=cambiame-s03 docker build --secret id=seal_key,env=SEAL_KEY .
```

Cómo sale y cómo entra son independientes: puede venir de una variable y montarse como archivo, o al revés.

### Como variable dentro del RUN

Muchas herramientas leen el token de una variable. Un índice privado de uv llamado `internal`:

```dockerfile
RUN --mount=type=secret,id=index_password,env=UV_INDEX_INTERNAL_PASSWORD \
    uv sync --locked
```

En el siguiente `RUN` la variable ya no existe. Prefiere el archivo si la herramienta lo admite: una variable la heredan todos los
procesos hijos, y algunos la imprimen al fallar.

### Demostrar que no quedó

Buscar en un contenedor no basta, porque no ves lo borrado en capas inferiores. Mira la imagen entera:

```bash
mkdir /tmp/img && docker save app:1 | tar -x -C /tmp/img
for blob in /tmp/img/blobs/sha256/*; do
  zcat -f "$blob" | grep -qa 'cambiame-s03' && echo "ENCONTRADA en $blob"
done
```

Son las capas, la configuración, los manifiestos y la procedencia. `zcat -f` descomprime lo que está comprimido y deja pasar el resto.

Que no aparezca el texto no prueba que no se filtrara **transformado**: en base64, o dentro de una dirección.

### Lo que el montaje no evita

BuildKit no vigila qué haces con el secreto. Esto lo filtra igual:

```dockerfile
# antipatron: lo escribe en una capa
RUN --mount=type=secret,id=token cp /run/secrets/token /app/token
# antipatron: lo escribe en la salida, que queda en el registro del build
RUN --mount=type=secret,id=token echo "uso $(cat /run/secrets/token)"
```

El segundo caso, probado: la salida del build decía `filtrado: cambiame-s03`. Otros parecidos: `set -x` en el shell, `curl -v`, o un
`git clone https://token@…`, que deja la dirección con el token en `.git/config`.

### Si ya se filtró

Primero cambia la clave. Borrar la imagen no la recupera: alguien pudo descargarla. Después corrige el Dockerfile y, por último, retira
lo publicado.

### Secretos de build y de ejecución

| | De build | De ejecución |
|---|---|---|
| Quién lo usa | Un `RUN` | El programa en marcha |
| Ejemplo | Token para descargar paquetes | Contraseña de la base de datos |
| Cómo | `--mount=type=secret` | Al arrancar: semanas 08 y 11 |

La contraseña de la base de datos no es un secreto de build. Si tu build la necesita, está haciendo un trabajo que le toca al
arranque.

Verificado con Docker 29.10.2 y buildx 0.39.1, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| `ARG TOKEN` «solo en la etapa de build» | Queda en el registro de builds y en la procedencia | `--mount=type=secret` |
| `COPY .npmrc` con el token y `RUN rm` | Sigue en la capa anterior | Montarlo como secreto |
| Copiar `~/.ssh/id_ed25519` | Publicas tu identidad | `--mount=type=ssh` |
| Secreto sin `required=true` | Un olvido da un build en verde y mal hecho | `required=true` siempre |
| Esperar que rotar la clave repita el paso | Sale `CACHED` con la clave vieja | `--no-cache-filter` con esa etapa y las que copian de ella |
| `ssh -o StrictHostKeyChecking=no` | Aceptas a cualquiera que se haga pasar por el servidor | `known_hosts` con la clave publicada |

## ✅ Checklist de Verificación

- [ ] Sé dónde aparece un `ARG` de una etapa que no se publica
- [ ] Sé unir `--secret` y `--mount` por su `id`
- [ ] Sé qué hace `required=true` y por qué lo pongo siempre
- [ ] Sé por qué cambiar un secreto no repite el paso
- [ ] Sé buscar una clave en todas las piezas de una imagen
- [ ] Sé qué recibe un `RUN` con `--mount=type=ssh`
- [ ] Sé dos formas de filtrar un secreto montado correctamente

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Cache mounts y caché externa](02-cache-mounts-y-cache-externa.md) | [Multiplataforma](04-multiplataforma.md) |
