# Práctica 02 — Secreto de build

> Una clave que el build necesita y que nadie más debe ver. La pasas de tres maneras, buscas dónde quedó en cada una y te quedas con
> la que no deja rastro.

**Tiempo estimado**: 45 min

## 🎯 Qué vas a conseguir

- Encontrar una clave pasada por `ARG` aunque la imagen final esté limpia
- Encontrar una clave copiada y borrada
- Usar `--mount=type=secret` y demostrar que la clave no quedó en la imagen
- Comprobar que cambiar un secreto no repite el paso
- Usar tu agente SSH dentro de un `RUN` sin copiar la clave

## 📋 Antes de empezar

- [Teoría 03](../1-teoria/03-secretos-y-ssh.md) leída
- Sabes por qué un `RUN rm` no borra de la capa anterior:
  [práctica 03 de la semana 02](../../week-02-imagenes_docker/2-practicas/03-contexto-y-dockerignore.md)
- `python3` y `ssh-agent` en tu equipo. Si no los tienes, sáltate la comprobación del paso 4 y el paso 6

La clave de laboratorio es `cambiame-s03`. No uses una real.

---

## Paso 1: El sello

**Por qué**: el build calcula un **sello**: un HMAC de la versión con una clave del equipo. Quien tenga la clave puede comprobar que
la versión la puso alguien autorizado. El sello es público y va en la imagen; la clave, no.

**Comando**:

```bash
mkdir -p ~/s03/02-secret && cd ~/s03/02-secret
cat > seal.py <<'EOF'
"""Calcula el sello de una versión: python seal.py ARCHIVO_CLAVE VERSION"""

import hashlib
import hmac
import sys
from pathlib import Path

key = Path(sys.argv[1]).read_bytes().strip()
if not key:
    sys.exit("la clave está vacía")
print(hmac.new(key, sys.argv[2].encode(), hashlib.sha256).hexdigest())
EOF
printf 'cambiame-s03\n' > seal_key.txt && chmod 600 seal_key.txt
printf 'seal_key.txt\n' > .gitignore
printf '*\n!seal.py\n' > .dockerignore
```

Prepara también el buscador. Guarda la imagen como archivos, descomprime cada pieza y busca la clave:

```bash
search() {
  rm -rf /tmp/s03-img && mkdir /tmp/s03-img
  docker save "$1" | tar -x -C /tmp/s03-img
  for blob in /tmp/s03-img/blobs/sha256/*; do
    zcat -f "$blob" | grep -qa 'cambiame-s03' && echo "ENCONTRADA en $(basename "$blob" | cut -c1-12)"
  done
  echo "fin de la búsqueda"
}
```

**Verifica**: `zcat -f` hace falta porque las capas van comprimidas; un `grep` directo no encontraría nada nunca.

```bash
cat .gitignore
# seal_key.txt
```

---

## Paso 2: Con ARG

**Por qué**: en la semana 02 viste que un `ARG` queda en `docker history`. Mucha gente responde: «lo uso solo en la primera etapa».
Compruébalo.

**Comando**:

```bash
cat > Dockerfile.arg <<'EOF'
FROM python:3.14.11-slim-trixie AS build
# antipatron
ARG SEAL_KEY
WORKDIR /src
COPY seal.py ./
RUN printf '%s' "$SEAL_KEY" > /tmp/key && python seal.py /tmp/key 1.0.0 > seal.txt && rm /tmp/key

FROM alpine:3.25.1
COPY --from=build /src/seal.txt /seal.txt
CMD ["cat", "/seal.txt"]
EOF
docker build -q -f Dockerfile.arg --build-arg SEAL_KEY="$(cat seal_key.txt)" -t s03-seal:arg .
search s03-seal:arg
# fin de la búsqueda
```

La imagen final está limpia. La clave no:

```bash
docker buildx history inspect | grep -A1 'BUILD ARG'
# BUILD ARG	VALUE
# SEAL_KEY	cambiame-s03
```

**Verifica**: tu motor guarda un registro de cada build con sus argumentos. Y si pides la procedencia completa, como hacen muchos
servidores de integración, la clave viaja con la imagen:

```bash
docker build -q --provenance=mode=max -f Dockerfile.arg \
  --build-arg SEAL_KEY="$(cat seal_key.txt)" -t s03-seal:max .
search s03-seal:max
# ENCONTRADA en 8570573a9e6c
# fin de la búsqueda
```

---

## Paso 3: Con COPY y rm

**Por qué**: es el otro intento habitual. La clave entra como archivo, se usa y se borra.

**Comando**:

```bash
cat > Dockerfile.copy <<'EOF'
FROM python:3.14.11-slim-trixie
WORKDIR /src
# antipatron
COPY seal.py seal_key.txt ./
RUN python seal.py seal_key.txt 1.0.0 > seal.txt && rm seal_key.txt
CMD ["cat", "/src/seal.txt"]
EOF
printf '*\n!seal.py\n!seal_key.txt\n' > Dockerfile.copy.dockerignore
docker build -q -f Dockerfile.copy -t s03-seal:copy .
docker run --rm s03-seal:copy ls
# seal.py
# seal.txt
```

**Verifica**: en el contenedor no se ve, en la capa sí.

```bash
search s03-seal:copy
# ENCONTRADA en 2caea4073a50
# fin de la búsqueda
```

---

## Paso 4: Con un secreto

**Por qué**: el archivo aparece en `/run/secrets/` mientras dura ese `RUN` y no se escribe en ninguna capa.

**Comando**:

```bash
cat > Dockerfile <<'EOF'
FROM python:3.14.11-slim-trixie AS seal
WORKDIR /src
COPY seal.py ./
RUN --mount=type=secret,id=seal_key,required=true \
    python seal.py /run/secrets/seal_key 1.0.0 > seal.txt
CMD ["cat", "/src/seal.txt"]
EOF
docker build . 2>&1 | tail -1
# ERROR: failed to build: failed to solve: secret seal_key: not found
```

Falla porque no pasaste la clave, y eso es lo que hace `required=true`. Pásala:

```bash
docker build -q --secret id=seal_key,src=seal_key.txt -t s03-seal:secret .
docker run --rm s03-seal:secret
# 679d8e0a62aafb5dbfd3d38d2712b8bdd9027a0fdd9aee8ede701e1996d06336
python3 seal.py seal_key.txt 1.0.0
# 679d8e0a62aafb5dbfd3d38d2712b8bdd9027a0fdd9aee8ede701e1996d06336
```

El sello coincide: el build leyó la clave de verdad.

**Verifica**: búscala en los tres sitios donde apareció antes.

```bash
search s03-seal:secret
# fin de la búsqueda
docker buildx history inspect | grep -c cambiame
# 0
docker run --rm s03-seal:secret ls /run/secrets
# ls: cannot access '/run/secrets': No such file or directory
```

---

## Paso 5: La clave cambia y el sello no

**Por qué**: BuildKit deja el contenido del secreto fuera de la caché a propósito: si contara, quedaría una huella de él. El precio es
que no se entera cuando rotas la clave.

**Comando**:

```bash
printf 'otra-clave\n' > other_key.txt
docker build --progress=plain --secret id=seal_key,src=other_key.txt -t s03-seal:other . 2>&1 | grep -A1 '\] RUN'
# #8 [seal 4/4] RUN --mount=type=secret,id=seal_key,required=true     python seal.py /run/secrets/seal_key 1.0.0 > seal.txt
# #8 CACHED
docker run --rm s03-seal:other
# 679d8e0a62aafb5dbfd3d38d2712b8bdd9027a0fdd9aee8ede701e1996d06336
```

Es el sello de la clave vieja. Repite solo esa etapa:

```bash
docker build -q --no-cache-filter seal --secret id=seal_key,src=other_key.txt -t s03-seal:other .
docker run --rm s03-seal:other
# (otro sello, distinto del anterior)
```

**Verifica**:

```bash
test "$(docker run --rm s03-seal:other)" = "$(python3 seal.py other_key.txt 1.0.0)" && echo "coincide"
# coincide
```

---

## Paso 6: SSH sin copiar la clave

**Por qué**: para clonar un repositorio privado durante el build hace falta tu clave SSH. `--mount=type=ssh` presta el agente: el
`RUN` puede pedir firmas, pero no leer la clave. Usas un agente y una clave de usar y tirar.

**Comando**:

```bash
cat > Dockerfile.ssh <<'EOF'
FROM alpine:3.25.1
# hadolint ignore=DL3018
RUN apk add --no-cache openssh-client-default
RUN --mount=type=ssh ssh-add -l
RUN ssh-add -l || echo "sin agente"
EOF
eval "$(ssh-agent -s)"
ssh-keygen -q -t ed25519 -N '' -C s03-throwaway -f key
ssh-add -q key
docker build --no-cache --progress=plain -f Dockerfile.ssh --ssh default . 2>&1 | grep -E 's03-throwaway|sin agente'
# #6 0.298 256 SHA256:8KAWeEqjFw0yjhNluHszGgD85YIfxNSod2zHfVZvOwM s03-throwaway (ED25519)
# #7 0.204 sin agente
ssh-agent -k
```

**Verifica**: el primer `RUN` vio la clave en el agente. El segundo, sin el montaje, ya no tenía agente.

---

## ✅ Resultado

- [ ] Encontraste la clave en el registro del build, en la procedencia y en una capa
- [ ] Construiste con un secreto y la búsqueda salió vacía
- [ ] Sabes por qué el sello no cambió al cambiar la clave, y cómo forzarlo
- [ ] Sabes qué ve un `RUN` con `--mount=type=ssh` y qué no

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `secret seal_key: not found` | Falta `--secret` o el `id` no coincide | El mismo `id` en el comando y en el Dockerfile |
| `failed to stat seal_key.txt` | Estás en otra carpeta | `cd ~/s03/02-secret` |
| `"/seal_key.txt": not found` en el paso 3 | Falta `Dockerfile.copy.dockerignore` | Créalo: el `.dockerignore` normal no deja pasar la clave |
| `history inspect` enseña otro build | Construiste otra cosa después | Mira el identificador con `docker buildx history ls` y pásalo |
| `ssh-add` falla dentro del build | No hay agente, o faltó `--ssh default` | `ssh-add -l` en tu terminal debe enseñar la clave |

## 🧹 Limpieza

El registro del build guarda la clave de laboratorio. Borra también los de esta práctica:

```bash
docker buildx history ls --format '{{.Ref}} {{.Name}}' | grep 02-secret | cut -d' ' -f1 | xargs -r docker buildx history rm
docker image rm s03-seal:arg s03-seal:max s03-seal:copy s03-seal:secret s03-seal:other
rm -rf /tmp/s03-img
rm -f ~/s03/02-secret/key ~/s03/02-secret/key.pub
```

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 01 — Cache mount con uv](01-cache-mount-con-uv.md) | [Práctica 03 — Multiplataforma con Go](03-multiplataforma-con-go.md) |
