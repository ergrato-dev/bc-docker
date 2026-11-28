# 📖 Glosario — Semana 10: Swarm en Producción

Términos clave de la semana, ordenados alfabéticamente.

---

## A

**Autolock**
Protección que cifra en disco las claves del clúster. Un manager reiniciado no funciona hasta ejecutar `docker swarm unlock` con la clave.

---

## C

**Config**
Objeto del clúster con datos no sensibles (por ejemplo, `nginx.conf`) que Swarm monta como archivo en las tareas que lo usan. Inmutable.

**Constraint**
Condición obligatoria de placement (`node.labels.db == true`). Si ningún nodo la cumple, la tarea queda `Pending`.

---

## D

**`depends_on` (en stacks)**
Opción de Compose que `docker stack deploy` ignora sin avisar. En un clúster las aplicaciones deben reintentar sus conexiones.

---

## F

**`failure_action`**
Qué hace Swarm si una actualización falla: `pause` (defecto), `continue` o `rollback`.

**`--force-new-cluster`**
Opción de `docker swarm init` que crea un clúster de un solo manager a partir del estado local. Se usa tras perder el quórum o al restaurar un backup.

---

## L

**Limits**
Máximo de CPU o memoria que puede usar un contenedor. Superar la memoria provoca que el contenedor muera (OOM) y se reemplace.

---

## M

**`monitor`**
Tiempo que Swarm vigila cada tarea nueva durante una actualización antes de darla por buena.

---

## O

**`order`**
Orden de reemplazo en una actualización: `stop-first` (defecto) para la vieja antes de arrancar la nueva; `start-first` hace lo contrario y evita perder capacidad.

---

## P

**Pending**
Estado de una tarea que el scheduler no puede asignar: sin nodo que cumpla constraints, sin recursos reservables o con los nodos válidos en `drain`.

**Placement preference (`spread`)**
Preferencia que reparte réplicas de forma equilibrada entre los valores de una label, por ejemplo zonas.

**`--prune`**
Opción de `docker stack deploy` que elimina los servicios que ya no están en el archivo.

---

## R

**Reservations**
Recursos que el scheduler garantiza a una tarea; solo la asigna a nodos con esa capacidad libre.

**Rollback**
Vuelta a la especificación anterior de un servicio, automática (`failure_action: rollback`) o manual (`docker service rollback`).

**Rolling update**
Actualización gradual de las tareas de un servicio, por lotes de `parallelism` con una pausa `delay`.

**Runbook**
Documento con los procedimientos de operación de un sistema: desplegar, actualizar, revertir, mantener y restaurar.

---

## S

**Secret (de Swarm)**
Objeto cifrado en el log Raft que se monta en memoria en `/run/secrets/` solo en las tareas autorizadas. Inmutable; se rota creando una versión nueva.

**Stack**
Conjunto de servicios, redes, volúmenes, secrets y configs desplegados desde un archivo Compose con `docker stack deploy`.

---

## U

**`update_config`**
Bloque de `deploy:` que define cómo se actualiza un servicio: `parallelism`, `delay`, `order`, `failure_action`, `monitor`, `max_failure_ratio`.

**Unlock key**
Clave que desbloquea un manager con autolock. Se consulta con `docker swarm unlock-key` y se rota con `--rotate`.

---

## 🔗 Navegación

[← Volver a la Semana 10](../README.md)
