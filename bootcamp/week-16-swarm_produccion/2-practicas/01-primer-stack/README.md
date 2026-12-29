# 💻 Ejercicio 01: Primer Stack

## 📋 Información del Ejercicio

| Atributo          | Valor                                                  |
| ----------------- | ------------------------------------------------------ |
| **Duración**      | 45 minutos                                             |
| **Nivel**         | Intermedio                                             |
| **Objetivos**     | Pasar de un `docker-compose.yml` a un stack en el clúster |
| **Prerequisitos** | Laboratorio de la semana 15 y la imagen `registry:5000/hello:1.0` |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Desplegar, inspeccionar, actualizar y eliminar un stack
- ✅ Identificar las opciones de Compose que Swarm ignora
- ✅ Comprobar que `.env` no se lee y cómo pasar variables
- ✅ Diagnosticar un servicio que se reinicia en bucle por un healthcheck heredado

> 💡 Si borraste el laboratorio, levántalo de nuevo ([semana 15, ejercicio 01](../../../week-15-docker_swarm/2-practicas/01-laboratorio-cluster/README.md)) y vuelve a publicar `registry:5000/hello:1.0`. `docker compose down -v` también borra las imágenes del registro ([ejercicio 03, parte 3](../../../week-15-docker_swarm/2-practicas/03-overlay-routing-mesh/README.md)).

---

## 📝 Instrucciones

### Parte 1: Un archivo Compose "de siempre" (10 min)

En tu máquina, dentro de `swarm-lab/`:

```bash
mkdir -p workspace/demo && cd workspace/demo
```

**`workspace/demo/stack.yml`**:

```yaml
services:
  web:
    build: .                              # ¿Qué hará Swarm con esto?
    image: registry:5000/hello:${WEB_VERSION:-1.0}
    container_name: demo-web              # ¿Y con esto?
    restart: always
    environment:
      NODE_NAME: "{{.Node.Hostname}}"
      ENTORNO: ${ENTORNO:-sin-definir}
    ports:
      - "8080:8080"
    depends_on:
      - cache
    deploy:
      replicas: 3

  cache:
    image: valkey/valkey:9.2.2-alpine

  worker:
    image: registry:5000/hello:1.0
    command: ["sh", "-c", "while true; do echo trabajando en $$HOSTNAME; sleep 5; done"]
```

**`workspace/demo/.env`**:

```bash
ENTORNO=desde-dotenv
```

---

### Parte 2: Desplegar (10 min)

```bash
cd ../..
docker compose exec manager1 sh
cd /workspace/demo
docker stack deploy -c stack.yml demo
# Ignoring unsupported options: build, restart
# Ignoring deprecated options:
# container_name: Setting the container name is not supported.
# Creating network demo_default
# Creating service demo_web
# ...
```

```bash
docker stack ls
docker stack services demo
docker stack ps demo --format '{{.Name}} {{.Node}} {{.CurrentState}}'
```

**TODO**: anota qué avisos aparecieron. `depends_on` no figura en ningún aviso. ¿Se aplicó?

```bash
docker service inspect demo_web --format '{{.Spec.TaskTemplate.ContainerSpec.Env}}'
# [ENTORNO=sin-definir NODE_NAME={{.Node.Hostname}}]     ← .env NO se leyó
```

---

### Parte 3: El worker que no para de morir (10 min)

```bash
sleep 60
docker service ps demo_worker --no-trunc --format '{{.CurrentState}} | {{.Error}}'
# Running ...
# Failed ... | task: non-zero exit (137): dockerexec: unhealthy container
```

**TODO**: explica por qué. Pista: `docker image inspect registry:5000/hello:1.0 --format '{{json .Config.Healthcheck}}'`.

Corrige `stack.yml` añadiendo al servicio `worker`:

```yaml
    healthcheck:
      disable: true
```

```bash
docker stack deploy -c stack.yml demo
# Updating service demo_worker ...   ← solo cambia lo que cambió
sleep 60
docker service ps demo_worker --filter desired-state=running
docker service logs --tail 3 demo_worker
```

---

### Parte 4: Variables y actualización (10 min)

```bash
ENTORNO=lab docker stack deploy -c stack.yml demo
docker service inspect demo_web --format '{{.Spec.TaskTemplate.ContainerSpec.Env}}'
# [ENTORNO=lab NODE_NAME={{.Node.Hostname}}]

# Otra forma: cargar el .env en el shell
set -a; . ./.env; set +a
docker stack config -c stack.yml | grep ENTORNO
#       ENTORNO: desde-dotenv
```

---

### Parte 5: Eliminar (5 min)

```bash
docker stack rm demo
docker stack ls
docker network ls --filter name=demo      # La red también se eliminó
exit
```

---

## ✅ Checklist de Verificación

- [ ] El stack `demo` se desplegó con 3 réplicas de `web`
- [ ] Sabes qué opciones se ignoraron y por qué
- [ ] Comprobaste que `.env` no se lee automáticamente
- [ ] El worker deja de reiniciarse con `healthcheck: disable: true`
- [ ] `docker stack rm` elimina servicios y redes del stack

---

## 🔗 Siguiente Ejercicio

[→ Ejercicio 02: Secrets y Rolling Updates](../02-secrets-rolling-updates/README.md)
