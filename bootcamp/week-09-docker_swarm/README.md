# 🐳 Semana 09: Docker Swarm — Clúster y Servicios

<p align="center">
  <img src="0-assets/week-09-header.svg" alt="Semana 09 - Docker Swarm: clúster y servicios" width="600">
</p>

## 🎯 Objetivos de Aprendizaje

Al finalizar esta semana, serás capaz de:

- ✅ Explicar qué es un orquestador y cuándo elegir Swarm frente a Compose o Kubernetes
- ✅ Crear un clúster Swarm con managers y workers
- ✅ Entender el quórum Raft y cuántos managers necesita un clúster
- ✅ Desplegar, escalar, actualizar y eliminar servicios
- ✅ Conectar servicios con redes overlay y publicar puertos con el routing mesh
- ✅ Distribuir imágenes propias a todos los nodos con un registro

---

## 📚 Requisitos Previos

Antes de comenzar esta semana, debes:

- ✅ Completar la Semana 08 (Seguridad y Producción)
- ✅ Dominar Docker Compose (semanas 06 y 07)
- ✅ Entender redes bridge y DNS interno (semana 04)

---

## 🗂️ Estructura de la Semana

```
week-09-docker_swarm/
├── README.md                    # Este archivo
├── rubrica-evaluacion.md        # Criterios de evaluación
├── 0-assets/                    # Diagramas SVG
├── 1-teoria/
│   ├── 01-introduccion-swarm.md
│   ├── 02-cluster-nodos.md
│   ├── 03-servicios.md
│   ├── 04-redes-overlay.md
│   └── 05-imagenes-registro.md
├── 2-ejercicios/
│   ├── 01-laboratorio-cluster/
│   ├── 02-servicios-escalado/
│   └── 03-overlay-routing-mesh/
├── 3-proyecto/                  # Proyecto semanal
│   └── README.md
├── 4-recursos/
│   ├── ebooks-free/
│   ├── videografia/
│   └── webgrafia/
└── 5-glosario/
    └── README.md
```

---

## 📝 Contenidos

### 📚 Teoría

| #   | Tema                              | Duración | Archivo                                                        |
| --- | --------------------------------- | -------- | -------------------------------------------------------------- |
| 1   | Introducción a Docker Swarm       | 20 min   | [01-introduccion-swarm.md](1-teoria/01-introduccion-swarm.md)  |
| 2   | Clúster y Nodos                   | 20 min   | [02-cluster-nodos.md](1-teoria/02-cluster-nodos.md)            |
| 3   | Servicios y Tareas                | 20 min   | [03-servicios.md](1-teoria/03-servicios.md)                    |
| 4   | Redes Overlay y Routing Mesh      | 20 min   | [04-redes-overlay.md](1-teoria/04-redes-overlay.md)            |
| 5   | Imágenes y Registro en el Clúster | 15 min   | [05-imagenes-registro.md](1-teoria/05-imagenes-registro.md)    |

### 💻 Ejercicios Guiados

| #   | Ejercicio                 | Duración | Carpeta                                                         |
| --- | ------------------------- | -------- | --------------------------------------------------------------- |
| 1   | Laboratorio de Clúster    | 45 min   | [01-laboratorio-cluster/](2-ejercicios/01-laboratorio-cluster/) |
| 2   | Servicios y Escalado      | 50 min   | [02-servicios-escalado/](2-ejercicios/02-servicios-escalado/)   |
| 3   | Overlay y Routing Mesh    | 55 min   | [03-overlay-routing-mesh/](2-ejercicios/03-overlay-routing-mesh/) |

### 🚀 Proyecto Semanal

**HelloCluster — Servicio replicado en un clúster de 3 nodos**

Montar un clúster Swarm, publicar una imagen propia en un registro privado y desplegar un servicio replicado, un servicio global y una red overlay, demostrando autorreparación y mantenimiento de nodos.

📁 [Ver instrucciones del proyecto](3-proyecto/README.md)

---

## ⏱️ Distribución del Tiempo

| Actividad     | Tiempo      |
| ------------- | ----------- |
| 📖 Teoría     | 1.5 horas   |
| 💻 Ejercicios | 2.5 horas   |
| 🚀 Proyecto   | 1.5 horas   |
| 📚 Recursos   | 0.5 horas   |
| **Total**     | **6 horas** |

---

## 📌 Entregables

- [ ] Ejercicios 01, 02 y 03 completados
- [ ] Proyecto HelloCluster con `deploy.sh` y README de evidencias
- [ ] Quiz teórico aprobado (≥70%)

---

## 🧪 Criterios de Evaluación

| Evidencia       | Peso | Criterio                             |
| --------------- | ---- | ------------------------------------ |
| 🧠 Conocimiento | 30%  | Quiz teórico aprobado (≥70%)         |
| 💪 Desempeño    | 40%  | Ejercicios completados correctamente |
| 📦 Producto     | 30%  | Proyecto funcional y documentado     |

📋 [Ver rúbrica detallada](rubrica-evaluacion.md)

---

## 💡 Conceptos Clave

- **Swarm mode**: orquestador integrado en Docker Engine, sin instalar nada más
- **Nodo**: cada Docker Engine del clúster, con rol manager o worker
- **Raft**: algoritmo con el que los managers acuerdan el estado del clúster
- **Servicio**: estado deseado (imagen, réplicas, red, puertos) que Swarm mantiene
- **Tarea**: un contenedor concreto que el scheduler asigna a un nodo
- **Overlay**: red virtual que une contenedores de distintos hosts
- **Routing mesh**: cualquier nodo acepta tráfico de un puerto publicado y lo reparte

---

## 🔗 Navegación

| ⬅️ Anterior                                              | 🏠 Inicio                   | Siguiente ➡️                                         |
| -------------------------------------------------------- | --------------------------- | ---------------------------------------------------- |
| [Semana 08](../week-08-seguridad_produccion/README.md)   | [Bootcamp](../../README.md) | [Semana 10](../week-10-swarm_produccion/README.md)   |

---

## 📚 Recursos Adicionales

- [Swarm mode overview](https://docs.docker.com/engine/swarm/)
- [Swarm mode key concepts](https://docs.docker.com/engine/swarm/key-concepts/)
- [Getting started with Swarm mode](https://docs.docker.com/engine/swarm/swarm-tutorial/)
- [Raft consensus in Swarm mode](https://docs.docker.com/engine/swarm/raft/)
- [Overlay network driver](https://docs.docker.com/engine/network/drivers/overlay/)
