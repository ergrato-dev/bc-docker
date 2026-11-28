# 📖 Glosario — Semana 09: Docker Swarm

Términos clave de la semana, ordenados alfabéticamente.

---

## A

**Advertise address (`--advertise-addr`)**
IP por la que los demás nodos llegan a este nodo. Se indica en `swarm init` y `swarm join` cuando el servidor tiene varias interfaces.

**Availability (disponibilidad)**
Estado de planificación de un nodo: `active` (recibe tareas), `pause` (no recibe nuevas) o `drain` (no recibe y mueve las actuales).

---

## D

**Default address pool**
Rango de IPs del que Swarm toma subredes para las redes overlay. Por defecto `10.0.0.0/8`; se cambia en `swarm init` con `--default-addr-pool` si choca con la red física.

**Digest**
Identificador `sha256:…` del contenido exacto de una imagen. Swarm traduce la etiqueta a digest al crear un servicio para que todos los nodos corran la misma imagen.

**Docker-in-Docker (DinD)**
Docker Engine ejecutándose dentro de un contenedor (`docker:dind`). En el bootcamp simula varios nodos en una sola máquina.

**dnsrr**
`endpoint_mode` en el que el nombre del servicio resuelve a las IPs de todas sus tareas en lugar de a una VIP.

**Drain**
Ver *Availability*. Se usa antes de mantenimiento o para que un manager no ejecute aplicaciones.

---

## E

**Endpoint mode**
Forma en que se exponen las réplicas dentro de la red: `vip` (por defecto) o `dnsrr`.

---

## G

**Global (modo)**
Servicio con exactamente una tarea por nodo disponible. Típico de agentes de monitorización y logs.

---

## I

**Ingress**
Red overlay especial creada por Swarm que transporta el tráfico de los puertos publicados (routing mesh).

---

## J

**Join token**
Secreto que autoriza a un nodo a unirse al clúster. Hay uno para workers y otro para managers; se rotan con `docker swarm join-token --rotate`.

---

## L

**Label de nodo**
Etiqueta clave=valor asignada a un nodo (`docker node update --label-add`), usada para decidir dónde corre cada servicio.

**Leader**
Manager que coordina el clúster en un momento dado. Si cae, los demás managers eligen otro.

---

## M

**Manager**
Nodo que guarda el estado del clúster, planifica tareas y atiende la API de gestión.

---

## N

**Nodo**
Cada Docker Engine que forma parte del clúster.

---

## O

**Orquestador**
Sistema que despliega y mantiene contenedores en varias máquinas según un estado deseado: Swarm, Kubernetes, Nomad.

**Overlay**
Red virtual que conecta contenedores de distintos hosts mediante VXLAN (UDP 4789).

---

## Q

**Quórum**
Mayoría de managers necesaria para cambiar el estado del clúster. Con N managers se toleran (N−1)/2 caídas.

---

## R

**Raft**
Algoritmo de consenso con el que los managers replican el estado y eligen líder.

**Reconciliación**
Bucle en el que Swarm compara el estado real con el deseado y crea o elimina tareas hasta igualarlos.

**Replicated (modo)**
Servicio con un número fijo de réplicas repartidas entre los nodos.

**Routing mesh**
Mecanismo por el que todos los nodos aceptan el tráfico de un puerto publicado y lo reenvían a una réplica sana.

---

## S

**Scheduler**
Componente del manager que decide en qué nodo se ejecuta cada tarea.

**Servicio**
Definición declarativa de una aplicación en Swarm: imagen, réplicas, redes, puertos, recursos.

**Swarm mode**
Modo de orquestación integrado en Docker Engine, basado en SwarmKit.

---

## T

**Tarea (task)**
Unidad de trabajo de un servicio: un contenedor asignado a un nodo. No se mueve; si falla, se crea otra.

**`tasks.<servicio>`**
Nombre DNS que resuelve a las IPs de todas las tareas de un servicio.

---

## V

**VIP (Virtual IP)**
IP estable de un servicio dentro de una overlay. Swarm balancea las conexiones a la VIP entre réplicas.

---

## W

**Worker**
Nodo que solo ejecuta tareas; no puede gestionar el clúster.

---

## 🔗 Navegación

[← Volver a la Semana 09](../README.md)
