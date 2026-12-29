# 📋 Rúbrica de Evaluación - Semana 16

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

| Tema                           | Puntos | Descripción                                          |
| ------------------------------ | ------ | ---------------------------------------------------- |
| Stacks                         | 6      | Opciones ignoradas, `depends_on`, variables y `.env` |
| Secrets y configs              | 7      | Inmutabilidad, rotación con versiones, `/run/secrets` |
| Rolling updates y rollback     | 9      | `update_config`, `start-first`, healthchecks, `monitor` |
| Placement, recursos, operación | 8      | Constraints vs preferencias, reservas, backup, autolock |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Primer Stack (12 pts)

| Criterio                                        | Puntos | Logrado |
| ----------------------------------------------- | ------ | ------- |
| Stack desplegado y gestionado con `docker stack` | 4      | ☐       |
| Explica las opciones ignoradas y el `.env`       | 4      | ☐       |
| Corrige el healthcheck heredado del worker      | 4      | ☐       |

### Ejercicio 02: Secrets y Rolling Updates (16 pts)

| Criterio                                     | Puntos | Logrado |
| -------------------------------------------- | ------ | ------- |
| Secret y config del clúster usados en el stack | 4    | ☐       |
| Actualización sin errores en el bucle de `curl` | 5     | ☐       |
| Rollback automático de la versión rota       | 4      | ☐       |
| Rotación de secret con nombre versionado     | 3      | ☐       |

### Ejercicio 03: Placement y Operación (12 pts)

| Criterio                                       | Puntos | Logrado |
| ---------------------------------------------- | ------ | ------- |
| Constraint por label y preferencia `spread`    | 4      | ☐       |
| Diagnóstico de tareas `Pending` (reservas y drain) | 4  | ☐       |
| Autolock activado, reinicio y desbloqueo       | 4      | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto Final: SecureShop en Swarm

| Criterio                              | Puntos | Descripción                                    |
| ------------------------------------- | ------ | ---------------------------------------------- |
| **Stack**                             | 12     |                                                |
| Servicios y redes `front`/`back`      | 3      | `back` interna; solo `proxy` publica puertos   |
| Secrets y configs del clúster         | 3      | Nada sensible en `environment`                 |
| Healthchecks + `update_config` completo | 3    | `start-first`, `failure_action: rollback`      |
| Placement y recursos                  | 3      | `db` fijada por label; limits y reservations   |
| **Operación demostrada**              | 12     |                                                |
| Actualización sin corte               | 4      | Bucle de `curl` con 0 errores                  |
| Rollback automático                   | 4      | Versión rota revertida sola                    |
| Rotación de secret                    | 2      | `_v1` → `_v2` sin redeploy manual de cada servicio |
| Mantenimiento de nodo                 | 2      | `drain` de un worker sin cortar el servicio    |
| **Documentación**                     | 6      |                                                |
| Runbook (despliegue, update, rollback, backup) | 4 | Comandos reproducibles                     |
| Evidencias                            | 2      | Salidas de comandos en el README               |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                                              |
| ---------------- | ------ | -------------------------------------------------------- |
| 🌟 Excelente     | 90-100 | Stack production-ready, operación demostrada y runbook   |
| ✅ Competente    | 70-89  | Stack funcional con secrets y rolling updates            |
| ⚠️ En desarrollo | 50-69  | Stack despliega pero sin rollback ni placement           |
| ❌ Insuficiente  | 0-49   | No logra desplegar el stack                              |

---

## 🎓 Evaluación Final del Bootcamp

### Resumen de Semanas

| Semana | Tema                     | Completado |
| ------ | ------------------------ | ---------- |
| 01     | Fundamentos de Docker    | ☐          |
| 02     | Imágenes Docker          | ☐          |
| 03     | Gestión de Contenedores  | ☐          |
| 04     | Redes en Docker          | ☐          |
| 05     | Volúmenes y Persistencia | ☐          |
| 06     | Docker Compose Básico    | ☐          |
| 07     | Docker Compose Avanzado  | ☐          |
| 08     | Seguridad y Producción   | ☐          |
| 09     | Docker Swarm             | ☐          |
| 10     | Swarm en Producción      | ☐          |

### Peso por Bloque

| Semanas              | Competencia                       | Peso    |
| -------------------- | --------------------------------- | ------- |
| 1-3: Fundamentos     | Contenedores, imágenes, gestión   | 15%     |
| 4-5: Infraestructura | Redes y volúmenes                 | 15%     |
| 6-7: Compose         | Multi-servicio, avanzado          | 20%     |
| 8: Seguridad         | Production-ready, CI/CD           | 20%     |
| **9-10: Swarm**      | **Clúster, stacks, operación**    | **30%** |

### Certificación

Para obtener la certificación del **Bootcamp Docker Zero to Hero**:

- ✅ Aprobar **todas** las semanas con mínimo 70 pts
- ✅ Completar el **proyecto final** de la semana 16
- ✅ Promedio general **≥ 75 pts**

---

## 🔗 Navegación

| ← Anterior                                                         | Actual              | Siguiente →              |
| ------------------------------------------------------------------ | ------------------- | ------------------------ |
| [Rúbrica Week-15](../week-15-docker_swarm/rubrica-evaluacion.md)   | **Rúbrica Week-16** | 🎓 ¡Bootcamp Completado! |
