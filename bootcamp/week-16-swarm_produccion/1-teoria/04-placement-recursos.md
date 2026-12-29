# 📍 Placement y Recursos

<p align="center">
  <img src="../0-assets/04-placement-recursos.svg" alt="Constraints, preferencias spread y reservas de recursos" width="800">
</p>

## ¿Dónde Corre Cada Servicio?

Por defecto el scheduler reparte tareas entre los nodos disponibles. Tres herramientas cambian eso:

| Herramienta        | Tipo        | Si no se cumple                    |
| ------------------ | ----------- | ---------------------------------- |
| **Constraints**    | Obligatorio | La tarea queda `Pending`           |
| **Preferences**    | Preferencia | Se reparte lo mejor posible        |
| **Reservations**   | Obligatorio | La tarea queda `Pending`           |

---

## Constraints

```yaml
    deploy:
      placement:
        constraints:
          - node.role == worker            # Nunca en managers
          - node.labels.db == true         # Solo en nodos con esta label
          - node.hostname != worker3       # Excluir un nodo concreto
```

| Atributo              | Ejemplo                         |
| --------------------- | ------------------------------- |
| `node.role`           | `manager` / `worker`            |
| `node.hostname`       | `worker1`                       |
| `node.id`             | `a5js8b5vjp70...`               |
| `node.labels.<clave>` | Labels puestas con `docker node update --label-add` |
| `node.platform.os`    | `linux`                         |
| `node.platform.arch`  | `x86_64` / `aarch64`            |

Varias constraints se combinan con **Y**.

---

## Preferencias: Repartir por Zonas

```yaml
    deploy:
      replicas: 3
      placement:
        preferences:
          - spread: node.labels.zona
```

Con nodos etiquetados `zona=a`, `zona=b` y `zona=c`, cada zona recibe una réplica. Si una zona (sala, rack, edificio) se cae, solo se pierde una parte del servicio.

```bash
docker service ps shop_api --filter desired-state=running --format '{{.Node}}' | sort | uniq -c
#   1 manager1
#   1 worker1
#   1 worker2
```

`max_replicas_per_node: 1` limita cuántas réplicas puede tener un mismo nodo.

---

## Recursos: Limits y Reservations

```yaml
    deploy:
      resources:
        limits:             # Techo: el contenedor no puede pasar de aquí
          cpus: "0.50"
          memory: 128M
        reservations:       # Garantía: el scheduler solo elige nodos con esto libre
          cpus: "0.10"
          memory: 64M
```

| Campo          | Lo aplica            | Si se supera / no hay              |
| -------------- | -------------------- | ---------------------------------- |
| `limits.memory` | El kernel del nodo  | El contenedor muere (OOM) y se reemplaza |
| `limits.cpus`   | El kernel del nodo  | Se ralentiza (throttling)          |
| `reservations`  | El scheduler        | La tarea queda `Pending`           |

```bash
docker service create --name gloton --reserve-memory 64G alpine:3.21 sleep infinity
docker service ps gloton --no-trunc
# Pending  "no suitable node (insufficient resources on 3 nodes)"
```

> 💡 Reserva lo que la aplicación necesita para funcionar en condiciones normales; limita lo máximo tolerable. Sin reservas, el scheduler puede amontonar servicios en un nodo hasta agotarlo.

---

## Servicios con Estado

Un volumen con el driver `local` vive **en un nodo concreto**. Si la base de datos se reprograma en otro nodo, arranca con un volumen vacío.

| Estrategia                                | Cuándo                                    |
| ----------------------------------------- | ----------------------------------------- |
| **Fijar el servicio a un nodo** (label)   | Lo más simple; el bootcamp usa esta       |
| Almacenamiento compartido (NFS)           | El servicio puede moverse entre nodos     |
| Base de datos fuera del clúster           | BD gestionada o servidor dedicado         |

```yaml
services:
  db:
    deploy:
      placement:
        constraints:
          - node.labels.db == true

volumes:
  db-data:                         # Local en el nodo con db=true
```

Volumen NFS (el servidor NFS debe existir y ser accesible desde todos los nodos):

```yaml
volumes:
  db-data:
    driver: local
    driver_opts:
      type: nfs
      o: "addr=192.168.10.50,rw,nfsvers=4"
      device: ":/exports/shop-db"
```

### Consecuencia al drenar

Si drenas el único nodo que cumple la constraint, la BD **no tiene adónde ir**:

```bash
docker node update --availability drain worker2
docker service ps shop_db --no-trunc
# Pending  "no suitable node (scheduling constraints not satisfied on 2 nodes;
#           1 node not available for new tasks)"
```

Es el comportamiento correcto: mejor una BD parada que una BD vacía. El mantenimiento de ese nodo implica una ventana de corte planificada, o tener réplica de BD en otro nodo.

---

## ✅ Resumen

- Constraints obligan; preferences reparten; reservations garantizan recursos
- `spread: node.labels.zona` reparte réplicas entre zonas
- `Pending` + `docker service ps --no-trunc` explica qué falta
- Servicios con estado: fíjalos por label o usa almacenamiento compartido

---

## 📚 Referencias

- [Control service placement](https://docs.docker.com/engine/swarm/services/#control-service-placement)
- [Compose Deploy Specification: placement y resources](https://docs.docker.com/reference/compose-file/deploy/)

---

## 📚 Siguiente Tema

[→ 05. Operación del Clúster](./05-operacion-cluster.md)
