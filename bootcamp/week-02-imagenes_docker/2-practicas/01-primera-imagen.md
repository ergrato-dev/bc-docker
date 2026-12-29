# Práctica 01 — Primera imagen

> Empaquetas un servidor web de diez líneas, miras qué añadiste a la imagen de Node y descubres por qué cambiar el código no
> cambia lo que está en marcha.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Escribir un Dockerfile con las cinco instrucciones que usa casi cualquier servicio
- Leer la salida del build paso a paso
- Comprobar que tus capas se apoyan en las de la imagen base
- Provocar y resolver los dos errores de build más comunes

## 📋 Antes de empezar

- [Teoría 01](../1-teoria/01-anatomia-imagen.md) y [teoría 02](../1-teoria/02-dockerfile-basico.md) leídas
- El puerto 3000 libre. Si no lo está, cambia el número de la izquierda en `-p 127.0.0.1:3000:3000` y en los `curl`

---

## Paso 1: Escribir la aplicación

**Por qué**: es un servidor sin dependencias, para que solo pienses en la imagen. No necesitas Node en tu equipo.

**Comando**:

```bash
mkdir -p ~/s02/01-primera && cd ~/s02/01-primera
echo '{ "type": "module" }' > package.json
cat > server.js <<'EOF'
import { createServer } from "node:http";

const port = 3000;

createServer((req, res) => {
  console.log(`${req.method} ${req.url}`);
  res.end("Hola desde mi primera imagen\n");
}).listen(port, () => console.log(`escuchando en ${port}`));
EOF
```

**Verifica**:

```bash
ls ~/s02/01-primera
# package.json  server.js
```

---

## Paso 2: Escribir el Dockerfile

**Por qué**: cada línea contesta a una pregunta. ¿Sobre qué? ¿Dónde? ¿Con qué archivos? ¿En qué puerto escucha? ¿Qué arranca?

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM node:24.24.0-alpine
WORKDIR /app
COPY package.json server.js ./
EXPOSE 3000
CMD ["node", "server.js"]
EOF
```

**Verifica**: BuildKit revisa el archivo sin construir nada.

```bash
docker build --check . 2>&1 | tail -1
# Check complete, no warnings found.
```

---

## Paso 3: Construir y leer la salida

**Por qué**: `--progress=plain` deja cada paso escrito. La primera vez descarga la imagen base y tarda más.

**Comando**:

```bash
docker build --progress=plain -t s02-hola:1 .
# ...
# #4 [internal] load build context
# #4 transferring context: 341B done
# ...
# #6 [2/3] WORKDIR /app
# #6 DONE 0.0s
#
# #7 [3/3] COPY package.json server.js ./
# #7 DONE 0.0s
# ...
# #8 naming to docker.io/library/s02-hola:1 done
```

Fíjate en que los pasos numerados son tres, y las instrucciones, cinco. `EXPOSE` y `CMD` no producen archivos: solo se anotan en la
configuración.

**Verifica**:

```bash
docker image ls s02-hola
# IMAGE        ID             DISK USAGE   CONTENT SIZE   EXTRA
# s02-hola:1   c41f1c3b7457        244MB         62.8MB
```

---

## Paso 4: Ejecutar tu imagen

**Por qué**: `EXPOSE` no publica el puerto. Sin `-p`, el servidor funciona y no puedes llegar a él.

**Comando**:

```bash
docker run -d --name s02-hola -p 127.0.0.1:3000:3000 s02-hola:1
sleep 1
curl http://127.0.0.1:3000/
# Hola desde mi primera imagen
```

**Verifica**: la petición quedó en los logs.

```bash
docker logs s02-hola
# escuchando en 3000
# GET /
```

---

## Paso 5: Ver qué añadiste

**Por qué**: tu imagen parece pesar 244 MB, pero casi todo es de Node y se comparte. Las capas de la base son las mismas, con el
mismo hash; tuyas son solo dos.

**Comando**:

```bash
docker history s02-hola:1 --format '{{.Size}}\t{{.CreatedBy}}' | cut -c1-60 | head -6
# 0B	CMD ["node" "server.js"]
# 0B	EXPOSE 3000/tcp
# 16.4kB	COPY package.json server.js ./ # buildkit
# 8.19kB	WORKDIR /app
# 0B	CMD ["node"]
# 0B	ENTRYPOINT ["docker-entrypoint.sh"]
```

Hay dos `CMD`: el de la imagen de Node y el tuyo. Cuenta el último.

**Verifica**: compara el número de capas de las dos imágenes.

```bash
docker image inspect node:24.24.0-alpine s02-hola:1 --format '{{len .RootFS.Layers}}'
# 4
# 6
```

---

## Paso 6: Mirar la capa de escritura

**Por qué**: el contenedor puede cambiar «sus» archivos sin tocar la imagen. `docker diff` enseña lo que se copió.

**Comando**:

```bash
docker exec s02-hola sh -c 'echo "// cambio" >> /app/server.js; rm /etc/motd; touch /tmp/a'
docker diff s02-hola
# C /tmp
# A /tmp/a
# C /app
# C /app/server.js
# C /etc
# D /etc/motd
```

El orden de las líneas puede variar.

**Verifica**: predice si la imagen cambió, y compruébalo con un contenedor nuevo.

```bash
docker run --rm s02-hola:1 tail -1 server.js
# }).listen(port, () => console.log(`escuchando en ${port}`));
docker run --rm s02-hola:1 ls /etc/motd
# /etc/motd
```

---

## Paso 7: Cambiar el código

**Por qué**: es la confusión más frecuente al empezar. La imagen es una foto del momento en que la construiste. Reiniciar el
contenedor no la actualiza.

**Comando**: cambia el mensaje y reinicia.

```bash
sed -i.bak 's/mi primera imagen/la versión 2/' server.js && rm server.js.bak
docker restart -t 1 s02-hola
sleep 1
curl http://127.0.0.1:3000/
# Hola desde mi primera imagen
```

Sigue el mensaje viejo. Hace falta una imagen nueva **y** un contenedor nuevo:

```bash
docker build --progress=plain -t s02-hola:2 . 2>&1 | grep -A1 -E '\] (WORKDIR|COPY)'
# #6 [2/3] WORKDIR /app
# #6 CACHED
# --
# #7 [3/3] COPY package.json server.js ./
# #7 DONE 0.0s
docker rm -f s02-hola
docker run -d --name s02-hola -p 127.0.0.1:3000:3000 s02-hola:2
sleep 1
```

`WORKDIR` salió de la caché. `COPY` se repitió porque cambió un archivo.

**Verifica**:

```bash
curl http://127.0.0.1:3000/
# Hola desde la versión 2
docker image ls s02-hola --format '{{.Tag}}' | sort
# 1
# 2
```

La versión 1 sigue ahí. Volver atrás es crear un contenedor con `s02-hola:1`.

---

## Paso 8: Romperlo a propósito

**Por qué**: vas a ver estos dos errores muchas veces. Conócelos cuando sabes la causa.

**Comando**: un archivo que no existe y una instrucción mal escrita.

```bash
sed 's/server.js .\//servidor.js .\//' Dockerfile > Dockerfile.roto
docker build -f Dockerfile.roto -t s02-hola:roto . 2>&1 | tail -1
# ERROR: failed to build: failed to solve: failed to compute cache key: failed to calculate checksum of ref …: "/servidor.js": not found
sed 's/^COPY/COPIA/' Dockerfile > Dockerfile.roto
docker build -f Dockerfile.roto -t s02-hola:roto . 2>&1 | tail -1
# ERROR: failed to build: failed to solve: dockerfile parse error on line 3: unknown instruction: COPIA (did you mean COPY?)
```

El primero falla al ejecutar el paso. El segundo, antes de empezar: el archivo ni siquiera se entiende.

**Verifica**: un build que falla no deja imagen.

```bash
docker image ls -q s02-hola:roto | wc -l
# 0
rm Dockerfile.roto
```

---

## ✅ Resultado

- [ ] Construiste `s02-hola:1` y `s02-hola:2` con un Dockerfile tuyo
- [ ] Sabes señalar qué capas son tuyas y cuáles de Node
- [ ] Sabes explicar por qué reiniciar no cargó el código nuevo
- [ ] Sabes distinguir un error de sintaxis de un archivo que falta

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `failed to read dockerfile: open Dockerfile: no such file or directory` | Estás en otra carpeta, o el archivo tiene otro nombre | `cd ~/s02/01-primera` y `ls` |
| `'docker buildx build' requires 1 argument` | Falta el punto final | `docker build -t s02-hola:1 .` |
| `port is already allocated` o `address already in use` | Algo usa el 3000 | Cambia el número de la izquierda en `-p` |
| `Cannot find module '/app/server.js'` | `server.js` no se copió a `/app` | Revisa el `COPY` y el `WORKDIR`, y reconstruye |
| `The container name "/s02-hola" is already in use` | Quedó de un intento anterior | `docker rm -f s02-hola` |

## 🧹 Limpieza

Borra solo lo que creó esta práctica. La imagen de Node se queda: la usas en las siguientes.

```bash
docker rm -f s02-hola
docker image rm s02-hola:1 s02-hola:2
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Multi-stage e imagen base](../1-teoria/06-multi-stage-e-imagen-base.md) | [Práctica 02 — Variables, argumentos y señales](02-variables-y-senales.md) |
