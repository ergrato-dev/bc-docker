# 📋 Rúbrica de Evaluación - Semana 07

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

| Tema            | Puntos | Descripción                         |
| --------------- | ------ | ----------------------------------- |
| Profiles        | 7      | Uso y casos de aplicación           |
| Healthchecks    | 8      | Configuración, depends_on condition |
| Secrets/Configs | 8      | Manejo seguro de datos              |
| Extends/Anchors | 7      | Reutilización de configuración      |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Profiles (12 pts)

| Criterio                | Puntos | Logrado |
| ----------------------- | ------ | ------- |
| Profile de desarrollo   | 4      | ☐       |
| Profile de producción   | 4      | ☐       |
| Servicios condicionales | 4      | ☐       |

### Ejercicio 02: Healthchecks (15 pts)

| Criterio                 | Puntos | Logrado |
| ------------------------ | ------ | ------- |
| Healthcheck configurado  | 5      | ☐       |
| depends_on con condition | 5      | ☐       |
| Verificación de estado   | 5      | ☐       |

### Ejercicio 03: Secrets (13 pts)

| Criterio                   | Puntos | Logrado |
| -------------------------- | ------ | ------- |
| Secret definido en Compose | 4      | ☐       |
| Servicio usa secret        | 5      | ☐       |
| Secret no expuesto en logs | 4      | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto: Microservicios con Compose

| Criterio                           | Puntos | Descripción              |
| ---------------------------------- | ------ | ------------------------ |
| **Arquitectura**                   | 10     |                          |
| Múltiples microservicios           | 4      | Al menos 3 servicios     |
| Comunicación definida              | 3      | Redes apropiadas         |
| Dependencias claras                | 3      | Orden de inicio correcto |
| **Características Avanzadas**      | 12     |                          |
| Healthchecks en servicios críticos | 4      | BD, API                  |
| Profiles implementados             | 4      | Dev vs Prod              |
| Secrets para credenciales          | 4      | No hardcodeadas          |
| **Documentación**                  | 8      |                          |
| README completo                    | 4      | Arquitectura explicada   |
| Comandos por entorno               | 4      | Cómo usar profiles       |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                                  |
| ---------------- | ------ | -------------------------------------------- |
| 🌟 Excelente     | 90-100 | Microservicios con todas las características |
| ✅ Competente    | 70-89  | Healthchecks y profiles funcionando          |
| ⚠️ En desarrollo | 50-69  | Algunas características implementadas        |
| ❌ Insuficiente  | 0-49   | No implementa características avanzadas      |

---

## 🔗 Navegación

| ← Anterior                                          | Actual              | Siguiente →                                         |
| --------------------------------------------------- | ------------------- | --------------------------------------------------- |
| [Rúbrica Week-06](../week-06-docker_compose_basico/rubrica-evaluacion.md) | **Rúbrica Week-07** | [Rúbrica Week-08](../week-08-seguridad_produccion/rubrica-evaluacion.md) |
