# 💻 Ejercicio 01: Laboratorio de Clúster Swarm

## 📋 Información del Ejercicio

| Atributo          | Valor                                          |
| ----------------- | ---------------------------------------------- |
| **Duración**      | 45 minutos                                     |
| **Nivel**         | Básico                                         |
| **Objetivos**     | Montar un clúster de 3 nodos en una sola máquina |
| **Prerequisitos** | Docker 27+ con Compose; 4 GB de RAM libres     |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Levantar 3 nodos Docker-in-Docker y un registro privado
- ✅ Crear el clúster con `docker swarm init`
- ✅ Unir workers con su token
- ✅ Promover y degradar nodos y razonar sobre el quórum

---

## 📝 Instrucciones

### Parte 1: Levantar el laboratorio (10 min)

```bash
mkdir -p swarm-lab/workspace && cd swarm-lab
```

**`docker-compose.yml`**:

```yaml
# Laboratorio Swarm: 3 nodos Docker-in-Docker + registro privado
name: swarm-lab

x-node: &node
  image: docker:29.10.0-dind
  privileged: true                      # DinD lo necesita: solo para laboratorio
  command: ["--insecure-registry=registry:5000"]
  networks:
    - lab

services:
  registry:
    image: registry:3.1.1
    networks:
      - lab

  manager1:
    <<: *node
    hostname: manager1
    ports:
      - "8080:8080"                     # Routing mesh hacia el host
    volumes:
      - ./workspace:/workspace          # Código para construir imágenes

  worker1:
    <<: *node
    hostname: worker1

  worker2:
    <<: *node
    hostname: worker2

networks:
  lab:
```

```bash
docker compose up -d
docker compose ps
# swarm-lab-manager1-1   Up
# swarm-lab-registry-1   Up
# swarm-lab-worker1-1    Up
# swarm-lab-worker2-1    Up
```

Cada `managerN`/`workerN` es un contenedor con **su propio Docker Engine**. Para trabajar "dentro" de un nodo:

```bash
docker compose exec manager1 sh      # Shell en manager1
docker version --format '{{.Server.Version}}'
# 29.10.0   ← el Engine del nodo, no el de tu máquina
exit
```

> ⚠️ `privileged: true` da al contenedor control casi total del host. Úsalo **solo** en este laboratorio.

---

### Parte 2: Crear el clúster (15 min)

```bash
# En manager1
docker compose exec manager1 sh
docker swarm init --advertise-addr eth0
# Swarm initialized: current node (ed5s3...) is now a manager.
# To add a worker to this swarm, run the following command:
#     docker swarm join --token SWMTKN-1-... 172.20.0.3:2377

docker swarm join-token -q worker    # Solo el token
exit
```

Copia el token y une cada worker usando el **nombre** del manager (la red del laboratorio resuelve `manager1`):

```bash
TOKEN=$(docker compose exec -T manager1 docker swarm join-token -q worker)

docker compose exec worker1 docker swarm join --token "$TOKEN" manager1:2377
# This node joined a swarm as a worker.
docker compose exec worker2 docker swarm join --token "$TOKEN" manager1:2377
```

```bash
docker compose exec manager1 docker node ls
# ID          HOSTNAME   STATUS  AVAILABILITY  MANAGER STATUS  ENGINE VERSION
# ed5s3... *  manager1   Ready   Active        Leader          29.10.0
# a5js8...    worker1    Ready   Active                        29.10.0
# frl1w...    worker2    Ready   Active                        29.10.0
```

Prueba a listar nodos desde un worker:

```bash
docker compose exec worker1 docker node ls
# Error response from daemon: This node is not a swarm manager. Worker nodes can't be used
# to view or modify cluster state. ...
```

Los comandos de gestión solo funcionan en managers.

---

### Parte 3: Managers y quórum (15 min)

```bash
docker compose exec manager1 sh
docker node promote worker1 worker2
docker node ls
# manager1   Leader
# worker1    Reachable
# worker2    Reachable
```

Ahora hay **3 managers**: el clúster tolera la caída de uno.

```bash
exit
docker compose stop worker2                       # Cae un manager
docker compose exec manager1 docker node ls       # Sigue funcionando: 2 de 3 = mayoría
# worker2   Down   Unreachable
docker compose stop worker1                       # Cae otro
sleep 20                                          # Raft tarda unos segundos en notarlo
docker compose exec manager1 docker service ls
# Error response from daemon: ... The swarm does not have a leader.
# It's possible that too few managers are online. Make sure more than half of the managers are online.
```

Con 1 de 3 managers no hay quórum: no se puede gestionar el clúster.

```bash
docker compose start worker1 worker2
# Espera hasta 1 minuto: los managers eligen líder de nuevo (puede ser otro nodo)
docker compose exec manager1 docker node ls       # Vuelve el quórum
docker compose exec manager1 docker node demote worker1 worker2
```

---

### Parte 4: Labels (5 min)

```bash
docker compose exec manager1 sh
docker node update --label-add zona=a worker1
docker node update --label-add zona=b worker2
docker node inspect worker1 --format '{{ .Spec.Labels }}'
# map[zona:a]
exit
```

Deja el laboratorio levantado para el ejercicio 02. Para apagarlo sin perder el clúster: `docker compose stop`. Para borrarlo todo: `docker compose down -v`.

---

## ✅ Checklist de Verificación

- [ ] `docker compose ps` muestra 4 contenedores `Up`
- [ ] `docker node ls` muestra 3 nodos `Ready`
- [ ] `docker node ls` desde un worker falla
- [ ] Con 3 managers, parar uno no rompe la gestión; parar dos sí
- [ ] Los workers tienen labels `zona=a` y `zona=b`

---

## 🔗 Siguiente Ejercicio

[→ Ejercicio 02: Servicios y Escalado](../02-servicios-escalado/README.md)
