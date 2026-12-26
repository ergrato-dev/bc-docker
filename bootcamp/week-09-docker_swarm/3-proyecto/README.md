# 🚀 Proyecto Semana 09 — HelloCluster

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 📋 Información del Proyecto

| Atributo     | Valor                                         |
| ------------ | --------------------------------------------- |
| **Nombre**   | HelloCluster — Servicio replicado en Swarm    |
| **Duración** | 1.5 horas                                     |
| **Nivel**    | Intermedio                                    |
| **Semana**   | 09 — Docker Swarm: clúster y servicios        |

---

## 🎯 Descripción

Vas a montar desde cero un clúster Swarm de 3 nodos y desplegar en él una aplicación propia, dejando todo automatizado en un script `deploy.sh` y documentado con evidencias.

| Servicio  | Imagen                           | Modo                 | Red         |
| --------- | -------------------------------- | -------------------- | ----------- |
| `web`     | `registry:5000/hellocluster:1.0` | replicated, 4 réplicas | `front-net` |
| `agente`  | `alpine:3.21`                    | global               | `front-net` |

`agente` escribe cada 10 segundos en su log el nombre de su nodo y la respuesta de `web`, demostrando que llega a las réplicas por DNS a través de la overlay.

> 📌 El dominio de la aplicación (qué devuelve `web`) lo asigna el instructor. La estructura técnica es la misma para todos.

---

## 📋 Requisitos

### Clúster

- [ ] Laboratorio de 3 nodos (ejercicio 01) o 3 VMs reales
- [ ] 1 manager y 2 workers
- [ ] Label `zona=a` en worker1 y `zona=b` en worker2

### Imagen

- [ ] Aplicación HTTP propia en el puerto 8080 que responda versión, contenedor y nodo
- [ ] Endpoint `/health`
- [ ] Dockerfile con imagen base de tag específico, usuario no-root y `HEALTHCHECK`
- [ ] Publicada en el registro como `registry:5000/hellocluster:1.0`

### Servicios

- [ ] Red overlay `front-net`
- [ ] `web` con 4 réplicas, puerto 8080 publicado y `NODE_NAME` con `{{.Node.Hostname}}`
- [ ] `agente` en modo global, conectado a `front-net`, que consulte `http://web:8080`

### Operación (evidencias en el README)

- [ ] Salida de `docker node ls` y `docker service ls`
- [ ] 8 peticiones a `localhost:8080` con respuestas de al menos 2 nodos distintos
- [ ] Autorreparación: `docker service ps web` antes y después de borrar un contenedor
- [ ] Drenado: worker1 en `drain` y `docker service ps web` sin tareas en worker1
- [ ] Logs de `agente` desde los 3 nodos (`docker service logs agente`)

---

## 🗂️ Estructura Esperada

```
hellocluster/
├── README.md              # Evidencias y explicación
├── docker-compose.yml     # Laboratorio (si usas DinD)
├── deploy.sh              # Desde clúster vacío hasta servicios funcionando
└── workspace/
    └── hellocluster/
        ├── Dockerfile
        ├── .dockerignore
        └── app.py
```

---

## 📦 Starter Code

### `deploy.sh`

```bash
#!/usr/bin/env bash
# Despliega HelloCluster en el laboratorio Swarm.
# Uso: ./deploy.sh   (desde la carpeta del laboratorio, con los nodos levantados)
set -euo pipefail

# Ejecuta un comando docker dentro de un nodo del laboratorio
en() { local nodo=$1; shift; docker compose exec -T "$nodo" "$@"; }

# 1. Clúster
# TODO: docker swarm init en manager1 (solo si no está activo:
#       docker info --format '{{.Swarm.LocalNodeState}}' devuelve "active")
# TODO: obtener el token de worker y unir worker1 y worker2
# TODO: labels zona=a (worker1) y zona=b (worker2)

# 2. Imagen
# TODO: build de /workspace/hellocluster como registry:5000/hellocluster:1.0
# TODO: push al registro

# 3. Red y servicios
# TODO: red overlay front-net
# TODO: servicio web (4 réplicas, puerto 8080, NODE_NAME por plantilla)
# TODO: servicio agente (global) que haga en bucle:
#       wget -qO- http://web:8080 y sleep 10

en manager1 docker service ls
```

> 💡 Haz el script **idempotente**: ejecutarlo dos veces no debe fallar. Pista: `docker service inspect web >/dev/null 2>&1` devuelve error si el servicio no existe; lo mismo con `docker network inspect front-net`.

---

## 🏁 Criterios de Aceptación

1. `docker compose down -v && docker compose up -d && ./deploy.sh` termina sin errores
2. `docker node ls` → 3 nodos `Ready`
3. `docker service ls` → `web 4/4` y `agente 3/3`
4. `curl localhost:8080` repetido → respuestas de al menos 2 nodos
5. `docker exec <contenedor web> id` → no muestra root
6. `docker service logs agente` → líneas de los 3 nodos con respuesta de `web`
7. Segunda ejecución de `./deploy.sh` → sin errores

---

## 📊 Evaluación

Ver criterios de Producto en la [rúbrica de la semana](../rubrica-evaluacion.md).

---

## 🔗 Navegación

[← Ejercicio 03](../2-ejercicios/03-overlay-routing-mesh/README.md) · [Semana 09](../README.md) · [Semana 10 →](../../week-10-swarm_produccion/README.md)
