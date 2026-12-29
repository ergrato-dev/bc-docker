# 📋 Rúbrica de Evaluación - Semana 04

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

| Tema                 | Puntos | Descripción                     |
| -------------------- | ------ | ------------------------------- |
| Ciclo de vida        | 8      | Estados, transiciones, comandos |
| Logs y debugging     | 6      | docker logs, inspect, diff      |
| Variables de entorno | 8      | ENV, -e, .env files             |
| Recursos y límites   | 8      | CPU, memoria, restart policies  |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Ciclo de Vida (12 pts)

| Criterio                      | Puntos | Logrado |
| ----------------------------- | ------ | ------- |
| Crear y ejecutar contenedores | 3      | ☐       |
| Pausar y reanudar             | 3      | ☐       |
| Detener y reiniciar           | 3      | ☐       |
| Eliminar contenedores         | 3      | ☐       |

### Ejercicio 02: Debugging (15 pts)

| Criterio                         | Puntos | Logrado |
| -------------------------------- | ------ | ------- |
| Usar docker logs correctamente   | 4      | ☐       |
| Usar docker inspect              | 4      | ☐       |
| Usar docker exec para debug      | 4      | ☐       |
| Identificar y resolver problemas | 3      | ☐       |

### Ejercicio 03: Gestión de Recursos (13 pts)

| Criterio                    | Puntos | Logrado |
| --------------------------- | ------ | ------- |
| Limitar memoria             | 4      | ☐       |
| Limitar CPU                 | 4      | ☐       |
| Configurar restart policy   | 3      | ☐       |
| Verificar límites aplicados | 2      | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto: Sistema de Monitoreo

| Criterio                             | Puntos | Descripción                  |
| ------------------------------------ | ------ | ---------------------------- |
| **Funcionalidad**                    | 12     |                              |
| Múltiples contenedores gestionados   | 4      | Al menos 3 contenedores      |
| Variables de entorno configuradas    | 4      | Usar -e o .env               |
| Contenedores con límites de recursos | 4      | CPU y memoria                |
| **Gestión**                          | 10     |                              |
| Script de inicio/parada              | 4      | Automatización básica        |
| Logs centralizados                   | 3      | Acceso a logs de todos       |
| Health checks configurados           | 3      | Verificación de salud        |
| **Documentación**                    | 8      |                              |
| README con instrucciones             | 4      | Cómo usar el sistema         |
| Diagrama de arquitectura             | 4      | Visualización de componentes |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                            |
| ---------------- | ------ | -------------------------------------- |
| 🌟 Excelente     | 90-100 | Gestión completa, debugging avanzado   |
| ✅ Competente    | 70-89  | Gestión básica funcional               |
| ⚠️ En desarrollo | 50-69  | Comandos básicos sin automatización    |
| ❌ Insuficiente  | 0-49   | No gestiona contenedores correctamente |

---

## 🔗 Navegación

| ← Anterior                                          | Actual              | Siguiente →                                         |
| --------------------------------------------------- | ------------------- | --------------------------------------------------- |
| [Rúbrica Week-02](../week-02-imagenes_docker/rubrica-evaluacion.md) | **Rúbrica Week-04** | [Rúbrica Week-05](../week-05-redes_docker/rubrica-evaluacion.md) |
