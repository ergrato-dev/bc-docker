# 💻 Ejercicio 02: Servicios y Escalado

## 📋 Información del Ejercicio

| Atributo          | Valor                                              |
| ----------------- | -------------------------------------------------- |
| **Duración**      | 50 minutos                                         |
| **Nivel**         | Básico-Intermedio                                  |
| **Objetivos**     | Crear, escalar, actualizar y reparar servicios     |
| **Prerequisitos** | Ejercicio 01 (laboratorio con 3 nodos)             |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Crear un servicio replicado y uno global
- ✅ Ver en qué nodo corre cada tarea
- ✅ Escalar y actualizar sin cortar el servicio
- ✅ Comprobar la autorreparación y el drenado de nodos

> 💡 Todos los comandos se ejecutan **dentro de manager1** salvo que se indique otro nodo:
> `docker compose exec manager1 sh`

---

## 📝 Instrucciones

### Parte 1: Primer servicio (10 min)

```bash
docker service create --name web --replicas 3 \
  --publish published=8080,target=80 nginx:1.30-alpine

docker service ls
docker service ps web
# web.1  manager1  Running
# web.2  worker1   Running
# web.3  worker2   Running
```

Desde **tu máquina** (fuera del laboratorio), el puerto 8080 de `manager1` está mapeado:

```bash
curl -s localhost:8080 | grep title
# <title>Welcome to nginx!</title>
```

**TODO**: anota qué nodo ejecuta cada réplica y compáralo con el de un compañero. ¿Es igual? ¿Por qué?

---

### Parte 2: Escalar (10 min)

```bash
docker service scale web=6
docker service ps web --filter desired-state=running
```

```bash
# ¿Cuántas réplicas hay por nodo?
docker service ps web --filter desired-state=running --format '{{.Node}}' | sort | uniq -c
#   2 manager1
#   2 worker1
#   2 worker2
```

El scheduler reparte (`spread`) las tareas entre nodos disponibles.

```bash
docker service scale web=2
```

---

### Parte 3: Autorreparación (10 min)

```bash
# Sal de manager1 y entra en un worker que tenga una réplica
exit
docker compose exec worker1 sh
docker ps --filter name=web
docker rm -f $(docker ps -q --filter name=web)
exit
```

```bash
docker compose exec manager1 docker service ps web
# web.1       worker1  Running   Running 2 seconds ago
#  \_ web.1   worker1  Shutdown  Failed 4 seconds ago   "task: non-zero exit (137)"
```

**TODO**: explica con tus palabras por qué aparece una tarea nueva en lugar de reiniciarse la anterior.

Ahora simula la caída de un **nodo entero**:

```bash
docker compose stop worker2
sleep 20
docker compose exec manager1 docker service ps web --filter desired-state=running
# Las réplicas de worker2 aparecen ahora en manager1 o worker1
docker compose start worker2
```

---

### Parte 4: Actualizar (10 min)

```bash
docker compose exec manager1 sh
docker service scale web=4
docker service update --env-add MENSAJE=hola web
docker service ps web
# Cada réplica antigua queda Shutdown y una nueva toma su lugar, de una en una
docker service inspect web --format '{{.Spec.TaskTemplate.ContainerSpec.Env}}'
# [MENSAJE=hola]
```

---

### Parte 5: Servicio global y drenado (10 min)

```bash
docker service create --name agente --mode global alpine:3.21 sleep infinity
docker service ps agente --format '{{.Node}} {{.CurrentState}}'
# manager1 Running ...
# worker1  Running ...
# worker2  Running ...
```

```bash
# Mantenimiento de worker1
docker node update --availability drain worker1
docker service ps web --filter desired-state=running --format '{{.Name}} {{.Node}}'
# Ninguna réplica de web en worker1
docker service ps agente --filter desired-state=running --format '{{.Node}}'
# El agente de worker1 también se detiene

docker node update --availability active worker1
docker service update --force web     # Rebalancear: reparte de nuevo entre los 3 nodos
```

### Limpieza

```bash
docker service rm web agente
```

---

## ✅ Checklist de Verificación

- [ ] `web` responde en `localhost:8080` desde tu máquina
- [ ] Al escalar a 6, hay 2 réplicas por nodo
- [ ] Al borrar un contenedor, aparece una tarea nueva
- [ ] Al parar un nodo, sus réplicas se mueven a otros
- [ ] `agente` tiene una tarea por nodo
- [ ] Con `drain`, el nodo queda sin tareas

---

## 🔗 Siguiente Ejercicio

[→ Ejercicio 03: Overlay y Routing Mesh](../03-overlay-routing-mesh/README.md)
