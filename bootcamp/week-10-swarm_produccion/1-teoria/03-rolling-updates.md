# 🔄 Rolling Updates y Rollback

<p align="center">
  <img src="../0-assets/03-rolling-updates.svg" alt="Rolling update start-first réplica a réplica con rollback automático" width="800">
</p>

## Actualizar sin Cortar el Servicio

Cambiar la imagen de un servicio con 3 réplicas no las reemplaza todas a la vez: Swarm las actualiza **por lotes**, según `update_config`.

```yaml
services:
  api:
    image: registry:5000/secureshop-api:${API_VERSION:-1.0}
    deploy:
      replicas: 3
      update_config:
        parallelism: 1            # Réplicas a la vez
        delay: 5s                 # Pausa entre lotes
        order: start-first        # Arranca la nueva antes de parar la vieja
        failure_action: rollback  # Si falla: volver a la versión anterior
        monitor: 20s              # Tiempo vigilando cada tarea nueva
        max_failure_ratio: 0      # Fallos tolerados (0 = ninguno)
      rollback_config:
        parallelism: 1
        order: start-first
```

| Opción              | Valores                         | Por defecto  |
| ------------------- | ------------------------------- | ------------ |
| `parallelism`       | Número de tareas por lote (0 = todas) | 1      |
| `delay`             | Duración entre lotes            | 0s           |
| `order`             | `stop-first` / `start-first`    | `stop-first` |
| `failure_action`    | `pause` / `continue` / `rollback` | `pause`  |
| `monitor`           | Tiempo de vigilancia tras cada lote | 5s       |
| `max_failure_ratio` | Proporción de fallos tolerada   | 0            |

---

## stop-first frente a start-first

| Orden          | Secuencia                                  | Efecto                              |
| -------------- | ------------------------------------------ | ----------------------------------- |
| `stop-first`   | Para la vieja → arranca la nueva           | Durante un momento hay una réplica menos |
| `start-first`  | Arranca la nueva → espera a que esté sana → para la vieja | Capacidad completa siempre; necesita recursos para una réplica extra |

Con `start-first` y un healthcheck correcto, un bucle de peticiones durante la actualización no ve **ningún** error:

```bash
# Terminal 1: tráfico continuo
while true; do curl -sf -m 2 localhost:8080 >/dev/null || echo ERROR; sleep 0.2; done

# Terminal 2: actualizar
API_VERSION=1.1 docker stack deploy -c stack.yml shop
```

> 💡 En el laboratorio del bootcamp, 75 segundos de tráfico durante el paso de 1.0 a 1.1 dieron 323 respuestas correctas y 0 errores.

---

## El Healthcheck Decide

Swarm considera que una tarea nueva "funciona" cuando:

1. El contenedor arranca y sigue vivo durante `monitor`
2. Si hay `HEALTHCHECK`, pasa a `healthy`

Sin healthcheck, una aplicación que arranca pero responde con errores **se da por buena**. Por eso el healthcheck es lo que convierte un rolling update en seguro.

---

## Rollback Automático

Con `failure_action: rollback`, si una tarea nueva falla durante `monitor`, Swarm detiene la actualización y vuelve a la imagen anterior:

```bash
API_VERSION=1.2 docker stack deploy -c stack.yml shop     # 1.2 tiene un fallo
# ...un minuto después
docker service inspect shop_api \
  --format '{{.UpdateStatus.State}} | {{.UpdateStatus.Message}}'
# rollback_completed | rollback completed
```

```bash
docker service ps shop_api
# shop_api.1      ...:1.1   Running
#  \_ shop_api.1  ...:1.2   Shutdown   "task: non-zero exit (137): dockerexec: unhealthy container"
```

### Rollback manual

```bash
docker service rollback shop_api      # Vuelve a la especificación anterior
```

> ⚠️ `docker service rollback` vuelve a la especificación **anterior del servicio**. Si después vuelves a ejecutar `docker stack deploy` con el archivo que apunta a la versión rota, la actualización se repite. Corrige el archivo o la variable antes de redesplegar.

---

## restart_policy

Distinto de las actualizaciones: qué hace Swarm cuando una tarea **termina**.

```yaml
    deploy:
      restart_policy:
        condition: on-failure     # none | on-failure | any (defecto)
        delay: 5s
        max_attempts: 3
        window: 60s
```

Para servicios de larga duración, el defecto (`any`) suele ser correcto. `on-failure` con `max_attempts` evita bucles infinitos en tareas que fallan siempre.

---

## ✅ Resumen

- `update_config` controla lotes, pausa, orden y qué hacer si falla
- `start-first` + healthcheck = actualización sin errores visibles
- `failure_action: rollback` revierte solo; `docker service rollback` a mano
- Corrige el archivo del stack tras un rollback o la actualización rota se repetirá

---

## 📚 Referencias

- [Apply rolling updates to a service](https://docs.docker.com/engine/swarm/swarm-tutorial/rolling-update/)
- [Compose Deploy Specification: update_config](https://docs.docker.com/reference/compose-file/deploy/#update_config)

---

## 📚 Siguiente Tema

[→ 04. Placement y Recursos](./04-placement-recursos.md)
