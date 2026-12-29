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

| Tema               | Puntos | Descripción                 |
| ------------------ | ------ | --------------------------- |
| Estructura YAML    | 8      | services, networks, volumes |
| Comandos Compose   | 8      | up, down, logs, ps, exec    |
| Dependencias       | 7      | depends_on, healthcheck     |
| Variables/Override | 7      | .env, override files        |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Primer Compose (12 pts)

| Criterio                       | Puntos | Logrado |
| ------------------------------ | ------ | ------- |
| docker-compose.yml válido      | 4      | ☐       |
| Servicio levanta correctamente | 4      | ☐       |
| Comandos básicos dominados     | 4      | ☐       |

### Ejercicio 02: Multi-Servicio (15 pts)

| Criterio                      | Puntos | Logrado |
| ----------------------------- | ------ | ------- |
| Múltiples servicios definidos | 5      | ☐       |
| Comunicación entre servicios  | 5      | ☐       |
| depends_on configurado        | 5      | ☐       |

### Ejercicio 03: Entornos (13 pts)

| Criterio                 | Puntos | Logrado |
| ------------------------ | ------ | ------- |
| Archivo .env funcional   | 4      | ☐       |
| Override para desarrollo | 5      | ☐       |
| Override para producción | 4      | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto: Stack LAMP/LEMP

| Criterio                    | Puntos | Descripción               |
| --------------------------- | ------ | ------------------------- |
| **Servicios**               | 12     |                           |
| Servidor web (nginx/apache) | 4      | Configurado correctamente |
| Aplicación (PHP/Node)       | 4      | Funcionando               |
| Base de datos               | 4      | Con persistencia          |
| **Configuración**           | 10     |                           |
| Redes definidas             | 3      | Aislamiento correcto      |
| Volúmenes para datos        | 3      | BD persistente            |
| Variables en .env           | 4      | Credenciales externas     |
| **Documentación**           | 8      |                           |
| README con instrucciones    | 4      | Cómo levantar el stack    |
| Comandos documentados       | 4      | up, down, logs, etc.      |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                       |
| ---------------- | ------ | --------------------------------- |
| 🌟 Excelente     | 90-100 | Stack completo con override files |
| ✅ Competente    | 70-89  | Multi-servicio funcional          |
| ⚠️ En desarrollo | 50-69  | Compose básico funciona           |
| ❌ Insuficiente  | 0-49   | No levanta servicios con Compose  |

---

## 🔗 Navegación

| ← Anterior                                          | Actual              | Siguiente →                                         |
| --------------------------------------------------- | ------------------- | --------------------------------------------------- |
| [Rúbrica Week-06](../week-06-volumenes_persistencia/rubrica-evaluacion.md) | **Rúbrica Week-07** | [Rúbrica Week-08](../week-08-docker_compose_avanzado/rubrica-evaluacion.md) |
