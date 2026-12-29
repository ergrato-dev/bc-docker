# 💻 Ejercicio 03: Placement y Operación del Clúster

## 📋 Información del Ejercicio

| Atributo          | Valor                                                    |
| ----------------- | -------------------------------------------------------- |
| **Duración**      | 50 minutos                                               |
| **Nivel**         | Intermedio-Avanzado                                      |
| **Objetivos**     | Controlar dónde corre cada servicio y operar el clúster  |
| **Prerequisitos** | Ejercicios 01 y 02                                       |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Fijar un servicio con estado a un nodo mediante labels
- ✅ Repartir réplicas por zonas con `spread`
- ✅ Diagnosticar tareas `Pending` por reservas y por drenado
- ✅ Activar autolock, reiniciar un manager y desbloquearlo

> 💡 Comandos dentro de `manager1` (`docker compose exec manager1 sh`) salvo que se indique otra cosa.

---

## 📝 Instrucciones

### Parte 1: Labels de zona y de base de datos (5 min)

```bash
docker node update --label-add zona=a worker1
docker node update --label-add zona=b worker2
docker node update --label-add zona=c manager1
docker node update --label-add db=true worker2

docker node ls -q | xargs docker node inspect \
  --format '{{.Description.Hostname}} {{.Spec.Labels}}'
```

---

### Parte 2: Constraint y spread (15 min)

**`workspace/placement/stack.yml`** (en tu máquina):

```yaml
services:
  web:
    image: registry:5000/hello:1.0
    environment:
      NODE_NAME: "{{.Node.Hostname}}"
    ports:
      - "8080:8080"
    deploy:
      replicas: 3
      placement:
        preferences:
          - spread: node.labels.zona
      resources:
        limits:
          memory: 128M
        reservations:
          memory: 32M

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password
    volumes:
      - db-data:/var/lib/postgresql/data
    deploy:
      placement:
        constraints:
          - node.labels.db == true
      resources:
        limits:
          memory: 256M

volumes:
  db-data:

secrets:
  db_password:
    external: true
    name: db_password_v1
```

```bash
printf 'S3cr3t-lab' | docker secret create db_password_v1 -
cd /workspace/placement
docker stack deploy --detach=false -c stack.yml plc

docker service ps plc_web --filter desired-state=running --format '{{.Node}}' | sort | uniq -c
#   1 manager1
#   1 worker1
#   1 worker2           ← una réplica por zona

docker service ps plc_db --format '{{.Node}} {{.CurrentState}}'
# worker2 Running       ← siempre en el nodo con db=true
```

**TODO**: escala `plc_web` a 6. ¿Cómo quedan repartidas? ¿Y a 4?

---

### Parte 3: Reservas imposibles (5 min)

```bash
docker service create --name gloton --reserve-memory 64G alpine:3.21 sleep infinity
# (Ctrl+C: el comando espera a que converja y nunca lo hará)
docker service ps gloton --no-trunc --format '{{.CurrentState}} | {{.Error}}'
# Pending ... | "no suitable node (insufficient resources on 3 nodes)"
docker service rm gloton
```

---

### Parte 4: Drenar el nodo de la base de datos (10 min)

```bash
docker node update --availability drain worker1
sleep 10
docker service ps plc_web --filter desired-state=running --format '{{.Node}}'
# La réplica de worker1 se movió; db sigue en worker2

docker node update --availability active worker1
docker node update --availability drain worker2
sleep 15
docker service ps plc_db --no-trunc --filter desired-state=running \
  --format '{{.CurrentState}} | {{.Error}}'
# Pending ... | "no suitable node (scheduling constraints not satisfied on 2 nodes;
#                1 node not available for new tasks)"
```

**TODO**: explica por qué es preferible `Pending` a que la BD arranque en otro nodo.

```bash
docker node update --availability active worker2
sleep 15
docker service ps plc_db --filter desired-state=running --format '{{.Node}} {{.CurrentState}}'
# worker2 Running       ← vuelve con sus datos
```

---

### Parte 5: Autolock (15 min)

```bash
docker swarm update --autolock=true
# To unlock a swarm manager after it restarts, run the `docker swarm unlock`
# command and provide the following key:
#     SWMKEY-1-...
exit
```

Guarda la clave y reinicia el manager desde tu máquina:

```bash
CLAVE=$(docker compose exec -T manager1 docker swarm unlock-key -q)
docker compose restart manager1
sleep 15
docker compose exec manager1 docker node ls
# Error response from daemon: Swarm is encrypted and needs to be unlocked before it can be used.

echo "$CLAVE" | docker compose exec -T manager1 docker swarm unlock
docker compose exec manager1 docker node ls      # Vuelve a funcionar
```

```bash
docker compose exec manager1 docker swarm update --autolock=false
```

### Limpieza

```bash
docker compose exec manager1 docker stack rm plc
```

---

## ✅ Checklist de Verificación

- [ ] `plc_web` reparte una réplica por zona
- [ ] `plc_db` solo corre en el nodo con `db=true`
- [ ] Entiendes el mensaje `insufficient resources`
- [ ] Al drenar worker2, la BD queda `Pending` y vuelve al reactivarlo
- [ ] Manager reiniciado con autolock no funciona hasta `docker swarm unlock`

---

## 🔗 Siguiente Paso

[→ Proyecto Final: SecureShop en Swarm](../../3-proyecto/README.md)
