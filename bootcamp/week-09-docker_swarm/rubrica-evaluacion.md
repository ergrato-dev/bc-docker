# 📋 Rúbrica de Evaluación - Semana 09

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## 📊 Resumen de Evaluación

| Evidencia       | Peso     | Puntos Máximos |
| --------------- | -------- | -------------- |
| 🧠 Conocimiento | 30%      | 30 pts         |
| 💪 Desempeño    | 40%      | 40 pts         |
| 📦 Producto     | 30%      | 30 pts         |
| **Total**       | **100%** | **100 pts**    |

**Nota mínima aprobatoria**: 70 puntos

---

## 🧠 Conocimiento (30 pts)

### Quiz Teórico

| Tema                          | Puntos | Descripción                                        |
| ----------------------------- | ------ | -------------------------------------------------- |
| Orquestación y Swarm          | 6      | Swarm vs Compose vs Kubernetes, cuándo elegir cada uno |
| Managers, workers y Raft      | 8      | Roles, quórum, tolerancia a fallos                 |
| Servicios y tareas            | 8      | Estado deseado, replicated vs global, reconciliación |
| Overlay, routing mesh y VIP   | 8      | Redes multi-host, puertos publicados, DNS de servicio |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Laboratorio de Clúster (12 pts)

| Criterio                                 | Puntos | Logrado |
| ---------------------------------------- | ------ | ------- |
| Laboratorio DinD levantado               | 3      | ☐       |
| `swarm init` y unión de 2 workers        | 5      | ☐       |
| Promover/degradar nodos y explicar quórum | 4      | ☐       |

### Ejercicio 02: Servicios y Escalado (14 pts)

| Criterio                                     | Puntos | Logrado |
| -------------------------------------------- | ------ | ------- |
| Crear, inspeccionar y escalar un servicio    | 5      | ☐       |
| Demostrar autorreparación (tarea eliminada)  | 5      | ☐       |
| Drenar un nodo y reactivarlo                 | 4      | ☐       |

### Ejercicio 03: Overlay y Routing Mesh (14 pts)

| Criterio                                        | Puntos | Logrado |
| ----------------------------------------------- | ------ | ------- |
| Red overlay y resolución DNS entre servicios    | 5      | ☐       |
| Routing mesh verificado desde el host           | 5      | ☐       |
| Imagen propia publicada en el registro y desplegada | 4  | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto: HelloCluster

| Criterio                         | Puntos | Descripción                                   |
| -------------------------------- | ------ | --------------------------------------------- |
| **Clúster**                      | 6      |                                               |
| 3 nodos unidos y `Ready`         | 3      | `docker node ls` como evidencia               |
| Labels de nodo aplicados         | 3      | `docker node inspect`                         |
| **Servicios**                    | 14     |                                               |
| Imagen propia en el registro     | 3      | Etiqueta específica, usuario no-root          |
| `web` con 4 réplicas y overlay   | 4      | Nombre del nodo vía plantilla `{{.Node.Hostname}}` |
| Servicio global `agente`         | 3      | Una tarea por nodo                            |
| Routing mesh y reparto de carga  | 4      | Respuestas desde varios nodos                 |
| **Operación y documentación**    | 10     |                                               |
| Autorreparación demostrada       | 3      | Evidencia antes/después                       |
| Drenado de nodo demostrado       | 3      | Tareas reprogramadas                          |
| `deploy.sh` reproducible + README | 4     | Desde cero hasta servicio funcionando         |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                                        |
| ---------------- | ------ | -------------------------------------------------- |
| 🌟 Excelente     | 90-100 | Clúster completo, operación demostrada y documentada |
| ✅ Competente    | 70-89  | Clúster y servicios funcionando, documentación básica |
| ⚠️ En desarrollo | 50-69  | Clúster parcial o servicios sin red overlay        |
| ❌ Insuficiente  | 0-49   | No logra un clúster funcional                      |

---

## 🔗 Navegación

| ← Anterior                                                                   | Actual              | Siguiente →                                                              |
| ---------------------------------------------------------------------------- | ------------------- | ------------------------------------------------------------------------ |
| [Rúbrica Week-08](../week-08-seguridad_produccion/rubrica-evaluacion.md)     | **Rúbrica Week-09** | [Rúbrica Week-10](../week-10-swarm_produccion/rubrica-evaluacion.md)     |
