# 📚 Stacks: Compose en el Clúster

<p align="center">
  <img src="../0-assets/01-stacks.svg" alt="Un archivo Compose desplegado como stack en el clúster" width="800">
</p>

## ¿Qué es un Stack?

Un **stack** es un grupo de servicios, redes, volúmenes, secrets y configs que se despliegan juntos desde **un archivo Compose**. Es a Swarm lo que `docker compose up` es a un solo host.

```bash
docker stack deploy -c stack.yml shop     # Crear o actualizar el stack "shop"
docker stack ls                           # Stacks del clúster
docker stack services shop                # Servicios y réplicas
docker stack ps shop                      # Tareas y en qué nodo están
docker stack rm shop                      # Eliminar (los volúmenes se conservan)
```

Todo lo que crea el stack lleva su nombre como prefijo: `shop_api`, `shop_db`, `shop_back`…

| Compose (un host)                | Stack (clúster)                       |
| -------------------------------- | ------------------------------------- |
| `docker compose up -d`           | `docker stack deploy -c stack.yml shop` |
| `docker compose ps`              | `docker stack services shop`          |
| `docker compose logs api`        | `docker service logs shop_api`        |
| `docker compose down`            | `docker stack rm shop`                |
| Red `bridge` por defecto         | Red `overlay` por defecto             |

---

## Mismo Archivo, Distintas Reglas

`docker stack deploy` lee el formato Compose, pero no todo tiene sentido en un clúster:

```bash
docker stack deploy -c stack.yml ign
# Ignoring unsupported options: build, restart
# Ignoring deprecated options:
# container_name: Setting the container name is not supported.
```

| Opción de Compose | En un stack                | Qué usar en su lugar                       |
| ----------------- | -------------------------- | ------------------------------------------ |
| `build`           | Ignorada                   | Imagen ya publicada en un registro (`image`) |
| `restart`         | Ignorada                   | `deploy.restart_policy`                    |
| `container_name`  | No soportada               | Nada: cada réplica necesita nombre propio  |
| `depends_on`      | **Ignorada sin avisar**    | Reintentos en la app + healthchecks        |
| `deploy.*`        | **Se aplica completo**     | —                                          |

### depends_on no existe en Swarm

En un clúster los servicios arrancan en paralelo y pueden reiniciarse en cualquier momento. La aplicación debe **reintentar** sus conexiones en lugar de suponer que la base de datos ya está lista.

```bash
docker service ps shop_proxy
# shop_proxy.1  Running
#  \_ shop_proxy.1  Failed  "task: non-zero exit (1)"   ← nginx arrancó antes que "api"
```

Nginx falla si el nombre de su `upstream` no resuelve al arrancar; Swarm lo reinicia y a la segunda ya existe. Es normal ver algún `Failed` inicial; lo importante es que el servicio **converja**.

---

## Variables y .env

`docker stack deploy` sustituye `${VARIABLE}` con el entorno del **shell**, pero **no lee el archivo `.env`**:

```yaml
services:
  api:
    image: registry:5000/secureshop-api:${API_VERSION:-1.0}
```

```bash
API_VERSION=1.1 docker stack deploy -c stack.yml shop   # ✅ variable del shell

set -a; . ./.env; set +a                                # ✅ cargar .env a mano
docker stack deploy -c stack.yml shop

docker stack config -c stack.yml                        # Ver el resultado ya sustituido
```

---

## Healthchecks Heredados

El `HEALTHCHECK` del Dockerfile se aplica a **todo** servicio que use la imagen. Si reutilizas la imagen de la API para un worker con otro `command`, el worker hereda un healthcheck HTTP que nunca pasará:

```bash
docker service ps shop_worker --no-trunc
# Failed  "task: non-zero exit (137): dockerexec: unhealthy container"
```

En Compose eso solo marca el contenedor como `unhealthy`; **en Swarm la tarea se mata y se reemplaza**, en bucle. Solución:

```yaml
  worker:
    image: registry:5000/secureshop-api:1.0
    command: ["python", "worker.py"]
    healthcheck:
      disable: true        # o un test propio del worker
```

---

## Actualizar un Stack

Volver a ejecutar `docker stack deploy` con el archivo modificado **solo cambia lo que cambió**:

```bash
docker stack deploy -c stack.yml shop
# Updating service shop_api (id: sfp1lt4ha0l6...)
# Updating service shop_db (id: q02ptlyugywc...)
```

Los servicios que ya no aparecen en el archivo **no se borran** salvo con `--prune`.

| Opción                    | Efecto                                                       |
| ------------------------- | ------------------------------------------------------------ |
| `--detach=false`          | Espera a que los servicios converjan y muestra el progreso   |
| `--prune`                 | Elimina servicios que ya no están en el archivo              |
| `--with-registry-auth`    | Envía las credenciales del registro a los nodos              |
| `-c base.yml -c prod.yml` | Combina archivos, como en Compose                            |

---

## ✅ Resumen

- Un stack es un archivo Compose desplegado en el clúster con `docker stack deploy`
- `build`, `restart`, `container_name` y `depends_on` no aplican; `deploy:` sí
- `.env` no se lee: exporta las variables en el shell
- El healthcheck de la imagen se hereda y en Swarm mata tareas: desactívalo donde no aplique

---

## 📚 Referencias

- [Deploy a stack to a swarm](https://docs.docker.com/engine/swarm/stack-deploy/)
- [docker stack deploy](https://docs.docker.com/reference/cli/docker/stack/deploy/)

---

## 📚 Siguiente Tema

[→ 02. Secrets y Configs del Clúster](./02-secrets-configs.md)
