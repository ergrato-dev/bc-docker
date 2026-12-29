# Práctica 02 — Explorar imágenes

> Miras una imagen por dentro antes de ejecutarla y mueves una etiqueta a propósito, para ver con tus ojos por
> qué dos equipos con «la misma etiqueta» pueden estar ejecutando cosas distintas.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Leer de una imagen qué ejecuta, qué puerto usa y para qué arquitectura es
- Ver de qué capas está hecha y cuánto pesa cada una
- Distinguir una etiqueta de un digest y ejecutar una imagen por su digest
- Mover una etiqueta y comprobar que el digest no se mueve

## 📋 Antes de empezar

- [Práctica 01](01-primer-contenedor.md) terminada
- Leído el apartado [Etiqueta y digest](../1-teoria/03-arquitectura-docker.md#etiqueta-y-digest)

---

## Paso 1: Descargar por versión

**Por qué**: `docker pull` descarga sin ejecutar. Pides una versión exacta porque una etiqueta general cambia sin
avisar. La línea `Digest` es la identidad de lo que has recibido.

**Comando**:

```bash
docker pull alpine:3.25.1
# 3.25.1: Pulling from library/alpine
# Digest: sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
# Status: Image is up to date for alpine:3.25.1
# docker.io/library/alpine:3.25.1
docker pull -q nginx:1.30.9-alpine
# docker.io/library/nginx:1.30.9-alpine
```

Fíjate en la última línea de cada descarga: es el nombre completo, con el registro que no escribiste.

**Verifica**:

```bash
docker image ls alpine:3.25.1
# IMAGE           ID             DISK USAGE   CONTENT SIZE   EXTRA
# alpine:3.25.1   deacde40308b       13.1MB         3.97MB
```

`CONTENT SIZE` es lo que se descargó, comprimido; `DISK USAGE`, lo que ocupa en tu disco. Una
`U` en `EXTRA` indica que algún contenedor la está usando.

---

## Paso 2: Preguntarle a la imagen qué hace

**Por qué**: antes de ejecutar algo que descargaste conviene saber qué arranca. La configuración de la imagen lo dice:
el programa inicial, los argumentos y el puerto en el que escucha.

**Comando**:

```bash
docker image inspect alpine:3.25.1 --format '{{.Os}}/{{.Architecture}} {{json .Config.Cmd}}'
# linux/amd64 ["/bin/sh"]
docker image inspect nginx:1.30.9-alpine --format '{{json .Config.Entrypoint}} {{json .Config.Cmd}}'
# ["/docker-entrypoint.sh"] ["nginx","-g","daemon off;"]
docker image inspect nginx:1.30.9-alpine --format '{{json .Config.ExposedPorts}} {{.Config.StopSignal}}'
# {"80/tcp":{}} SIGQUIT
```

En un Mac con Apple silicon leerás `linux/arm64`.

**Verifica**: responde sin mirar arriba. Si ejecutas la imagen de Alpine sin decirle qué programa quieres, ¿qué
arranca? ¿En qué puerto escucha nginx dentro del contenedor? Usarás las dos respuestas en las prácticas 03 y 05.

---

## Paso 3: Ver las capas

**Por qué**: una imagen es una pila de capas de solo lectura. `docker history` enseña qué instrucción creó cada una,
con la más reciente arriba. Las filas de `0B` solo cambian la configuración y no añaden archivos.

**Comando**:

```bash
docker history nginx:1.30.9-alpine --format '{{.Size}}\t{{.CreatedBy}}' | grep -v '^0B' | cut -c1-70
# 51.8MB	RUN /bin/sh -c set -x     && apkArch="$(cat …
# 16.4kB	COPY 30-tune-worker-processes.sh /docker-ent…
# 12.3kB	COPY 20-envsubst-on-templates.sh /docker-ent…
# 12.3kB	COPY 15-local-resolvers.envsh /docker-entryp…
# 12.3kB	COPY 10-listen-on-ipv6-by-default.sh /docker…
# 8.19kB	COPY docker-entrypoint.sh / # buildkit
# 11.8MB	RUN /bin/sh -c set -x     && addgroup -g 101…
# 9.09MB	ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…
```

Lee la última fila: esta imagen de nginx está construida sobre Alpine 3.24.4.

**Verifica**: cuenta las capas con archivos y compáralas con las filas de arriba.

```bash
docker image inspect nginx:1.30.9-alpine --format '{{len .RootFS.Layers}}'
# 8
docker image inspect alpine:3.25.1 --format '{{len .RootFS.Layers}}'
# 1
```

---

## Paso 4: Una imagen, varias arquitecturas

**Por qué**: el mismo nombre sirve para un portátil Intel y para un Mac con ARM porque apunta a un **índice**, una
lista con un manifiesto por plataforma. `imagetools inspect` lo lee del registro sin descargar capas.

**Comando**:

```bash
docker buildx imagetools inspect alpine:3.25.1 | grep -E '^(Name|MediaType|Digest)|Platform' | head -8
# Name:      docker.io/library/alpine:3.25.1
# MediaType: application/vnd.oci.image.index.v1+json
# Digest:    sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
#   Platform:    linux/amd64
#   Platform:    unknown/unknown
#   ...
```

Las entradas `unknown/unknown` no son plataformas rotas: guardan datos sobre cómo se construyó cada imagen.

**Verifica**: cuántas plataformas de verdad ofrece esta etiqueta.

```bash
docker buildx imagetools inspect alpine:3.25.1 | grep Platform | grep -vc unknown
# 8
```

---

## Paso 5: Ejecutar por digest

**Por qué**: con `nombre@sha256:...` pides un contenido exacto. Si el registro entregara otra cosa, Docker lo
rechazaría, porque comprueba el hash de lo que recibe.

**Comando**: guarda el digest en una variable y úsalo.

```bash
DIGEST=$(docker image inspect alpine:3.25.1 --format '{{index .RepoDigests 0}}')
echo "$DIGEST"
# alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
docker run --rm "$DIGEST" cat /etc/alpine-release
# 3.25.1
```

Si tu digest es otro, la etiqueta se ha vuelto a publicar desde que se escribió esta práctica. Es justo lo que vas a
reproducir en el paso siguiente.

**Verifica**:

```bash
echo "$DIGEST" | grep -cE '@sha256:[0-9a-f]{64}$'
# 1
```

---

## Paso 6: Mover una etiqueta

**Por qué**: una etiqueta es un puntero. Quien puede escribir en un registro puede hacer que apunte a otra imagen con
el mismo nombre. Lo reproduces en tu equipo con una etiqueta tuya, `s01-base:1`.

**Comando**:

```bash
docker image tag alpine:3.25.1 s01-base:1
BEFORE=$(docker image inspect s01-base:1 --format '{{.Id}}')
docker run --rm --entrypoint cat s01-base:1 /etc/alpine-release
# 3.25.1
docker image tag nginx:1.30.9-alpine s01-base:1
AFTER=$(docker image inspect s01-base:1 --format '{{.Id}}')
docker run --rm --entrypoint cat s01-base:1 /etc/alpine-release
# 3.24.4
```

El mismo comando, con la misma etiqueta, ha dado dos resultados. No hubo ningún aviso.

**Verifica**: la etiqueta se movió; el digest que guardaste en el paso 5 sigue llevando al mismo sitio.

```bash
[ "$BEFORE" != "$AFTER" ] && echo "la etiqueta apunta a otra imagen"
# la etiqueta apunta a otra imagen
docker run --rm "$DIGEST" cat /etc/alpine-release
# 3.25.1
```

---

## ✅ Resultado

- [ ] Sabes qué ejecuta una imagen antes de ejecutarla
- [ ] Sabes leer `docker history` y distinguir una capa con archivos de una de configuración
- [ ] Has ejecutado una imagen por su digest
- [ ] Has visto una etiqueta cambiar de imagen y sabes qué habrías notado tú, y qué no

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `failed to resolve reference ... not found` | La etiqueta no existe o está mal escrita | Compruébala en la página de la imagen en Docker Hub |
| `docker run` con el digest falla con `invalid reference format` | La variable `DIGEST` está vacía: abriste otra terminal | Repite la primera línea del paso 5 |
| `docker image ls` muestra otras columnas | Tu instalación conserva el almacén de imágenes antiguo | No es un error: [teoría 03](../1-teoria/03-arquitectura-docker.md#el-almacén-de-imágenes) |
| `unable to delete ... container ... is using` | Un contenedor, quizá parado, usa la imagen | `docker ps -a --filter ancestor=alpine:3.25.1` y borra ese contenedor si es tuyo |

## 🧹 Limpieza

`docker image rm` con una etiqueta quita solo esa etiqueta. La imagen de nginx sigue, porque tiene otro nombre, y la
usas en la práctica siguiente.

```bash
docker image rm s01-base:1
# Untagged: s01-base:1
docker image ls --format '{{.Repository}}:{{.Tag}}' nginx:1.30.9-alpine
# nginx:1.30.9-alpine
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 01 — Primer contenedor](01-primer-contenedor.md) | [Práctica 03 — Ciclo básico con nginx](03-ciclo-basico-con-nginx.md) |
