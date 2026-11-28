# ⚙️ Servicios y Tareas

<p align="center">
  <img src="../0-assets/03-servicios.svg" alt="Un servicio genera tareas que el scheduler reparte entre nodos" width="800">
</p>

## Servicio, Tarea y Contenedor

| Concepto       | Qué es                                          | Comando                |
| -------------- | ----------------------------------------------- | ---------------------- |
| **Servicio**   | Estado deseado: imagen, réplicas, red, puertos  | `docker service ls`    |
| **Tarea**      | Una "ranura" del servicio asignada a un nodo    | `docker service ps`    |
| **Contenedor** | Lo que la tarea ejecuta en ese nodo             | `docker ps` en el nodo |

Una tarea **nunca se mueve**. Si su contenedor falla, la tarea termina y el manager crea **otra** tarea nueva, quizá en otro nodo. Por eso `docker service ps` muestra el historial con tareas `Shutdown` o `Failed`.

---

## Crear un Servicio

```bash
docker service create \
  --name web \
  --replicas 3 \
  --publish published=8080,target=80 \
  nginx:1.30-alpine

docker service ls
# ID       NAME  MODE        REPLICAS  IMAGE              PORTS
# 53inu…   web   replicated  3/3       nginx:1.30-alpine  *:8080->80/tcp

docker service ps web
# NAME   NODE      DESIRED STATE  CURRENT STATE
# web.1  manager1  Running        Running 8 seconds ago
# web.2  worker2   Running        Running 5 seconds ago
# web.3  worker1   Running        Running 5 seconds ago
```

Opciones frecuentes de `docker service create`:

| Opción                         | Equivalente en Compose             |
| ------------------------------ | ---------------------------------- |
| `--replicas 3`                 | `deploy.replicas: 3`               |
| `--publish 8080:80`            | `ports: ["8080:80"]`               |
| `--env CLAVE=valor`            | `environment:`                     |
| `--network app-net`            | `networks:`                        |
| `--mount type=volume,src=datos,dst=/data` | `volumes:`             |
| `--limit-memory 256M`          | `deploy.resources.limits.memory`   |
| `--health-cmd "curl -f …"`     | `healthcheck:`                     |

---

## Inspeccionar y Ver Logs

```bash
docker service inspect web --pretty     # Configuración legible
docker service logs -f web              # Logs de todas las réplicas, en cualquier nodo
docker service ps web --no-trunc        # Errores completos de tareas fallidas
```

> 💡 Si un servicio queda en `0/3`, el motivo casi siempre está en la columna `ERROR` de `docker service ps --no-trunc`: imagen inexistente, sin recursos o sin nodo que cumpla las restricciones.

---

## Escalar

```bash
docker service scale web=5
# o bien
docker service update --replicas 5 web
```

A diferencia de `docker compose --scale`, varias réplicas **sí** pueden publicar el mismo puerto: el routing mesh reparte el tráfico (teoría 04).

---

## Modos: Replicated y Global

| Modo           | Tareas                       | Uso típico                               |
| -------------- | ---------------------------- | ---------------------------------------- |
| **replicated** | El número que indiques       | APIs, webs, workers                      |
| **global**     | Exactamente una por nodo     | Agentes de monitorización, recolectores de logs |

```bash
docker service create --name agente --mode global alpine:3.21 sleep infinity
docker service ps agente
# agente.xxx  manager1  Running
# agente.yyy  worker1   Running
# agente.zzz  worker2   Running
```

Al unir un nodo nuevo, el servicio global arranca solo una tarea en él.

También existen `--mode replicated-job` y `--mode global-job` para tareas que se ejecutan una vez y terminan (migraciones, backups).

---

## Plantillas por Tarea

Algunas opciones aceptan **plantillas Go** que se resuelven en cada tarea:

```bash
docker service create --name web \
  --env NODE_NAME="{{.Node.Hostname}}" \
  --hostname "web-{{.Task.Slot}}" \
  registry:5000/hello:1.0
```

| Plantilla              | Valor                             |
| ---------------------- | --------------------------------- |
| `{{.Node.Hostname}}`   | Hostname del nodo                 |
| `{{.Node.ID}}`         | ID del nodo                       |
| `{{.Service.Name}}`    | Nombre del servicio               |
| `{{.Task.Slot}}`       | Número de réplica (1, 2, 3…)      |

---

## Actualizar y Eliminar

```bash
docker service update --image registry:5000/hello:1.1 web  # Nueva imagen, réplica a réplica
docker service update --env-add LOG_LEVEL=debug web      # Añadir variable
docker service update --publish-add 8443:443 web         # Añadir puerto
docker service update --force web                        # Recrear tareas sin cambiar nada
docker service rm web
```

Cada `update` reemplaza tareas de una en una por defecto. La semana 10 controla ese proceso (`update_config`) y su vuelta atrás.

---

## Autorreparación

```bash
# En un worker: matar los contenedores de "web" que corren allí
docker rm -f $(docker ps -q --filter name=web)

# En el manager, segundos después
docker service ps web
# web.2       worker1  Running   Running 3 seconds ago
#  \_ web.2   worker1  Shutdown  Failed 5 seconds ago   "task: non-zero exit (137)"
```

Lo mismo ocurre si un nodo deja de responder: tras unos segundos sus tareas pasan a otros nodos.

---

## ✅ Resumen

- Un **servicio** define el estado deseado; las **tareas** lo materializan
- `replicated` para N copias; `global` para una por nodo
- `docker service ps --no-trunc` explica casi cualquier problema
- Las plantillas `{{.Node.Hostname}}` y `{{.Task.Slot}}` personalizan cada réplica

---

## 📚 Referencias

- [Deploy services to a swarm](https://docs.docker.com/engine/swarm/services/)
- [docker service create](https://docs.docker.com/reference/cli/docker/service/create/)

---

## 📚 Siguiente Tema

[→ 04. Redes Overlay y Routing Mesh](./04-redes-overlay.md)
