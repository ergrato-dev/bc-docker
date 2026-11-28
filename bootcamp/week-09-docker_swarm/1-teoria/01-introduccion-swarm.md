# 🐝 Introducción a Docker Swarm

<p align="center">
  <img src="../0-assets/01-introduccion-swarm.svg" alt="Compose en un host frente a Swarm en varios hosts" width="800">
</p>

## Del Host Único al Clúster

Hasta ahora todo corría en **una sola máquina**. Docker Compose levanta varios contenedores, pero si ese host se apaga, se apaga toda la aplicación. Tampoco puede repartir carga entre varias máquinas.

Un **orquestador** resuelve eso. Recibe una descripción de lo que quieres ("3 réplicas de la API, publicadas en el puerto 80") y se encarga de:

- Repartir los contenedores entre varias máquinas
- Reemplazar los que fallan, incluso si cae una máquina entera
- Balancear el tráfico entre réplicas
- Actualizar la aplicación sin cortar el servicio
- Distribuir secretos y configuración de forma segura

> 💡 **Analogía**: Compose es un director de orquesta con un solo músico que toca varios instrumentos. Swarm dirige a una orquesta completa: si un músico falta, otro ocupa su silla y el concierto sigue.

---

## ¿Qué es Swarm Mode?

**Swarm mode** es el orquestador que viene **dentro de Docker Engine**. No hay que instalar nada: el mismo `dockerd` que ya usas puede formar un clúster con un comando.

```bash
docker swarm init        # Este Docker Engine pasa a ser manager de un clúster nuevo
docker info | grep Swarm
# Swarm: active
```

Está construido sobre **SwarmKit**, parte del proyecto Moby, y sigue mantenido junto con Docker Engine.

> ⚠️ No confundir con **Docker Swarm "classic"**, un producto anterior (2014-2016) que se instalaba aparte y está retirado. Todo lo de este bootcamp es **Swarm mode**, el integrado.

---

## Compose, Swarm y Kubernetes

| Aspecto               | Docker Compose         | Docker Swarm                    | Kubernetes                        |
| --------------------- | ---------------------- | ------------------------------- | --------------------------------- |
| **Alcance**           | Un host                | Varios hosts                    | Varios hosts                      |
| **Instalación**       | Plugin de Docker       | Incluido en Docker Engine       | Distribución aparte (k3s, kubeadm, gestionado) |
| **Formato**           | `compose.yml`          | El mismo `compose.yml` + `deploy:` | Manifiestos propios (Deployment, Service…) |
| **Curva**             | Baja                   | Baja-media                      | Alta                              |
| **Alta disponibilidad** | No                   | Sí                              | Sí                                |
| **Autoescalado**      | No                     | No (escalado manual)            | Sí (HPA)                          |
| **Ecosistema**        | —                      | Reducido                        | Enorme (operators, Helm, CNCF)    |
| **Ideal para**        | Desarrollo, 1 servidor | Equipos pequeños, 2-20 nodos    | Plataformas grandes, multi-equipo |

### ¿Cuándo elegir Swarm?

- ✅ El equipo ya domina Docker y Compose
- ✅ Pocos servidores propios (on-premise, VMs) y sin plataforma gestionada
- ✅ Se necesita alta disponibilidad y despliegues sin corte, no un ecosistema completo
- ✅ Se quiere reutilizar los `compose.yml` existentes

### ¿Cuándo no?

- ❌ Necesitas autoescalado, CRDs u operators
- ❌ Ya hay un clúster Kubernetes gestionado en la organización
- ❌ Cientos de nodos o muchos equipos compartiendo el clúster

> 💡 El camino no siempre es Kubernetes. Para muchos sistemas institucionales con pocos servidores, Swarm da el 80% del valor con el 20% de la complejidad.

---

## Arquitectura en una Página

| Componente   | Qué hace                                                                 |
| ------------ | ------------------------------------------------------------------------ |
| **Manager**  | Guarda el estado del clúster, decide dónde corre cada tarea, expone la API |
| **Worker**   | Ejecuta las tareas que le asignan los managers                           |
| **Raft**     | Algoritmo de consenso con el que los managers acuerdan el estado         |
| **Servicio** | Definición del estado deseado: imagen, réplicas, red, puertos            |
| **Tarea**    | Un contenedor concreto de un servicio, asignado a un nodo                |

```bash
# Todos los comandos de gestión se lanzan contra un manager
docker node ls             # Nodos del clúster
docker service ls          # Servicios
docker service ps web      # Tareas del servicio "web" y en qué nodo están
```

Los managers también ejecutan tareas por defecto. En clústeres grandes se **drenan** para que solo gestionen (lo verás en la teoría 02).

---

## Modelo Declarativo

Swarm es **declarativo**: describes el estado que quieres y Swarm hace que se cumpla, una y otra vez.

```bash
docker service create --name web --replicas 3 -p 8080:80 nginx:1.30-alpine
```

Si un contenedor muere, el manager ve que hay 2 réplicas en lugar de 3 y crea otra. Si un nodo entero desaparece, reprograma sus tareas en los demás. Este bucle se llama **reconciliación**.

| Imperativo (`docker run`)        | Declarativo (`docker service`)        |
| -------------------------------- | ------------------------------------- |
| "Ejecuta este contenedor"        | "Quiero 3 réplicas de esto, siempre"  |
| Si muere, queda muerto (o `restart`) | Si muere, se reemplaza en cualquier nodo |
| Ligado a un host                 | Independiente del host                |

---

## ✅ Resumen

- Swarm mode es el orquestador integrado en Docker Engine
- Un clúster tiene managers (deciden) y workers (ejecutan)
- Defines **servicios** (estado deseado); Swarm crea y mantiene **tareas**
- Reutiliza el formato Compose, por eso es la continuación natural de las semanas 06 y 07

---

## 📚 Referencias

- [Swarm mode overview](https://docs.docker.com/engine/swarm/)
- [Swarm mode key concepts](https://docs.docker.com/engine/swarm/key-concepts/)

---

## 📚 Siguiente Tema

[→ 02. Clúster y Nodos](./02-cluster-nodos.md)
