# Práctica 03 — Contexto y .dockerignore

> Publicas sin querer un `.env`, lo borras, y lo recuperas de una capa que ya no se ve. Después lo arreglas de la única forma que
> funciona: que no llegue a entrar.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Medir lo que tu build transfiere
- Extraer un archivo «borrado» de una imagen
- Escribir los dos tipos de `.dockerignore` y ver qué deja pasar cada uno
- Comprobar cómo un `README.md` puede romper la caché

## 📋 Antes de empezar

- [Teoría 04](../1-teoria/04-contexto-de-build.md) leída
- Git instalado

---

## Paso 1: Un proyecto con cosas que no deberían salir

**Por qué**: es la forma de cualquier proyecto real: poco código, muchas dependencias, un `.env` y el historial de Git.

**Comando**: `dd` crea un archivo de 80 MB que hace de dependencias. El token es inventado.

```bash
mkdir -p ~/s02/03-contexto && cd ~/s02/03-contexto
mkdir -p src node_modules/fake && git init -q
echo 'console.log("app en marcha");' > src/index.js
echo '# Mi app' > README.md
echo 'API_TOKEN=cambiame' > .env
dd if=/dev/urandom of=node_modules/fake/big.bin bs=1M count=80 2> /dev/null
cat > Dockerfile <<'EOF'
FROM node:24.24.0-alpine
WORKDIR /app
COPY . .
CMD ["node", "src/index.js"]
EOF
```

**Verifica**:

```bash
ls -A
# .env  .git  Dockerfile  README.md  node_modules  src
```

---

## Paso 2: Construir y mirar dentro

**Por qué**: `COPY . .` hace exactamente lo que dice.

**Comando**:

```bash
docker build --progress=plain -t s02-ctx:1 . 2>&1 | grep 'transferring context'
# #3 transferring context: 2B done
# #5 transferring context: 83.94MB 0.2s done
```

La primera línea busca un `.dockerignore` que no existe. La segunda es tu carpeta entera.

**Verifica**:

```bash
docker run --rm s02-ctx:1 ls -A
# .env
# .git
# Dockerfile
# README.md
# node_modules
# src
docker run --rm s02-ctx:1 cat .env
# API_TOKEN=cambiame
```

---

## Paso 3: El arreglo que no arregla

**Por qué**: la reacción natural es borrar lo que sobra. Compruébalo antes de fiarte.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM node:24.24.0-alpine
WORKDIR /app
COPY . .
RUN rm -rf .env node_modules
CMD ["node", "src/index.js"]
EOF
docker build -q -t s02-ctx:2 .
docker run --rm s02-ctx:2 ls -A
# .git
# Dockerfile
# README.md
# src
```

Parece resuelto. Mira el tamaño y las capas:

```bash
docker image ls s02-ctx --format '{{.Tag}} {{.Size}}' | sort
# 1 412MB
# 2 412MB
docker history s02-ctx:2 --format '{{.Size}}\t{{.CreatedBy}}' | head -3
# 0B	CMD ["node" "src/index.js"]
# 8.19kB	RUN /bin/sh -c rm -rf .env node_modules # bu…
# 84MB	COPY . . # buildkit
```

**Verifica**: recupera el archivo. `docker save` exporta la imagen, y cada capa es un tar que se puede abrir.

```bash
mkdir /tmp/s02-capas
docker save s02-ctx:2 | tar -x -C /tmp/s02-capas
for blob in /tmp/s02-capas/blobs/sha256/*; do tar -xzOf "$blob" app/.env 2> /dev/null; done
# API_TOKEN=cambiame
for blob in /tmp/s02-capas/blobs/sha256/*; do tar -tzf "$blob" 2> /dev/null | grep '\.wh\.'; done
# app/.wh..env
# app/.wh.node_modules
rm -r /tmp/s02-capas
```

El `RUN rm` solo añadió dos marcadores que tapan los originales. Si esta imagen se hubiera publicado, el token ya no sería secreto. Lo
correcto entonces es **cambiar el token**, no la imagen.

---

## Paso 4: Una lista de exclusiones

**Por qué**: lo que no entra en el contexto no puede acabar en ninguna capa.

**Comando**: quita el `RUN` y excluye lo que sobra.

```bash
cat > Dockerfile <<'EOF'
FROM node:24.24.0-alpine
WORKDIR /app
COPY . .
CMD ["node", "src/index.js"]
EOF
printf '.git\n.env*\n**/node_modules\n' > .dockerignore
docker build -q -t s02-ctx:3 .
docker run --rm s02-ctx:3 ls -A
# .dockerignore
# Dockerfile
# README.md
# src
```

**Verifica**: ahora alguien del equipo deja un archivo nuevo. ¿Entra?

```bash
echo 'clave privada inventada' > deploy.pem
docker build -q -t s02-ctx:3 .
docker run --rm s02-ctx:3 ls deploy.pem
# deploy.pem
```

Entró. La lista solo excluye lo que alguien recordó escribir.

---

## Paso 5: Una lista de permitidos

**Por qué**: se invierte el riesgo. Lo nuevo queda fuera hasta que alguien decida que hace falta.

**Comando**:

```bash
printf '*\n!src/\n' > .dockerignore
docker build -q -t s02-ctx:4 .
docker run --rm s02-ctx:4 ls -A
# src
docker run --rm s02-ctx:4
# app en marcha
```

**Verifica**: ni la clave ni nada más, y la imagen vuelve al tamaño de la base.

```bash
docker image ls s02-ctx --format '{{.Tag}} {{.Size}}' | sort
# 1 412MB
# 2 412MB
# 3 244MB
# 4 244MB
```

---

## Paso 6: El README que rompía la caché

**Por qué**: con `COPY . .`, cualquier archivo del contexto cuenta. Un cambio en la documentación repite la capa, y todas las siguientes.

**Comando**: edita el `README.md` y construye con cada lista.

```bash
echo 'una línea más' >> README.md
printf '.git\n.env*\n**/node_modules\n' > .dockerignore
docker build --progress=plain -t s02-ctx:3 . 2>&1 | grep -A1 '\] COPY'
# #7 [3/3] COPY . .
# #7 DONE 0.0s
printf '*\n!src/\n' > .dockerignore
docker build --progress=plain -t s02-ctx:4 . 2>&1 | grep -A1 '\] COPY'
# #7 [3/3] COPY . .
# #7 CACHED
```

**Verifica**: responde. Si después de ese `COPY` hubiera una instalación de dependencias, ¿qué habría costado corregir una errata en el
README con cada lista?

---

## Paso 7: Los límites del contexto

**Por qué**: estos dos fallos se parecen y tienen causas distintas.

**Comando**: pide un archivo de la carpeta superior y otro que tú mismo excluiste.

```bash
printf 'FROM node:24.24.0-alpine\nCOPY ../01-primera/server.js ./\n' > Dockerfile.fuera
docker build -f Dockerfile.fuera . 2>&1 | tail -1 | grep -o '"/.*'
# "/01-primera/server.js": not found
printf 'FROM node:24.24.0-alpine\nCOPY README.md ./\n' > Dockerfile.excluido
docker build -f Dockerfile.excluido . 2>&1 | tail -1 | grep -o '"/.*'
# "/README.md": not found
```

**Verifica**: el `README.md` existe en tu carpeta. Para el build, no.

```bash
ls README.md
# README.md
```

Ante un `not found` de un archivo que ves en tu disco, mira el `.dockerignore`.

---

## ✅ Resultado

- [ ] Recuperaste `.env` de una imagen donde `ls` no lo mostraba
- [ ] Sabes qué hay que hacer si un secreto ya se publicó
- [ ] Sabes por qué `deploy.pem` entró con una lista y no con la otra
- [ ] Sabes explicar por qué el README rompía la caché
- [ ] Sabes las dos causas de un `not found` en un `COPY`

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| Transfiere unos bytes en lugar de 83 MB | BuildKit ya tenía esos archivos de un build anterior | Es normal: solo viajan los cambios |
| `tar` no encuentra `app/.env` | Construiste `s02-ctx:2` con el `.dockerignore` puesto | Bórralo y repite el paso 3 |
| `.env` sigue en la imagen 3 | El `.dockerignore` no está en la carpeta que pasas como contexto | `ls -A` en `~/s02/03-contexto` |
| `Cannot find module '/app/src/index.js'` | Falta `!src/` en la lista de permitidos | Añádelo **después** del `*`: gana la última regla |

## 🧹 Limpieza

```bash
docker image rm s02-ctx:1 s02-ctx:2 s02-ctx:3 s02-ctx:4
rm -r ~/s02/03-contexto/node_modules
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 02 — Variables, argumentos y señales](02-variables-y-senales.md) | [Práctica 04 — Multi-stage con Go](04-multi-stage-con-go.md) |
