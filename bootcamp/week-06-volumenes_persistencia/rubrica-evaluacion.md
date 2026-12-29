# 📋 Rúbrica de Evaluación - Semana 06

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

| Tema             | Puntos | Descripción                 |
| ---------------- | ------ | --------------------------- |
| Tipos de storage | 8      | Volumes, bind mounts, tmpfs |
| Named volumes    | 8      | Creación, gestión, uso      |
| Bind mounts      | 7      | Sintaxis, casos de uso      |
| Backup/Restore   | 7      | Estrategias, comandos       |

**Puntos Conocimiento: \_\_\_ / 30**

---

## 💪 Desempeño (40 pts)

### Ejercicio 01: Volúmenes Básicos (12 pts)

| Criterio               | Puntos | Logrado |
| ---------------------- | ------ | ------- |
| Crear named volume     | 4      | ☐       |
| Montar en contenedor   | 4      | ☐       |
| Verificar persistencia | 4      | ☐       |

### Ejercicio 02: Bind Mounts (14 pts)

| Criterio               | Puntos | Logrado |
| ---------------------- | ------ | ------- |
| Bind mount básico      | 4      | ☐       |
| Hot reload funcionando | 5      | ☐       |
| Mount de solo lectura  | 5      | ☐       |

### Ejercicio 03: Backup y Restore (14 pts)

| Criterio                      | Puntos | Logrado |
| ----------------------------- | ------ | ------- |
| Crear backup del volumen      | 5      | ☐       |
| Restaurar en volumen nuevo    | 5      | ☐       |
| Script de backup automatizado | 4      | ☐       |

**Puntos Desempeño: \_\_\_ / 40**

---

## 📦 Producto (30 pts)

### Proyecto: Base de Datos Persistente

| Criterio               | Puntos | Descripción              |
| ---------------------- | ------ | ------------------------ |
| **Configuración**      | 10     |                          |
| BD con named volume    | 4      | Volumen dedicado         |
| Datos persisten        | 3      | Sobrevive restart        |
| Configuración correcta | 3      | Variables de entorno     |
| **Backup System**      | 12     |                          |
| Script de backup       | 4      | Automatizado             |
| Backup comprimido      | 4      | .tar.gz o similar        |
| Restore funcional      | 4      | Datos recuperables       |
| **Documentación**      | 8      |                          |
| README completo        | 4      | Instrucciones claras     |
| Proceso documentado    | 4      | Backup/restore explicado |

**Puntos Producto: \_\_\_ / 30**

---

## 📝 Niveles de Desempeño

| Nivel            | Puntos | Descripción                             |
| ---------------- | ------ | --------------------------------------- |
| 🌟 Excelente     | 90-100 | Backup automatizado, restore verificado |
| ✅ Competente    | 70-89  | Persistencia correcta, backup manual    |
| ⚠️ En desarrollo | 50-69  | Volúmenes creados sin backup            |
| ❌ Insuficiente  | 0-49   | No configura persistencia               |

---

## 🔗 Navegación

| ← Anterior                                          | Actual              | Siguiente →                                         |
| --------------------------------------------------- | ------------------- | --------------------------------------------------- |
| [Rúbrica Week-05](../week-05-redes_docker/rubrica-evaluacion.md) | **Rúbrica Week-06** | [Rúbrica Week-07](../week-07-docker_compose_basico/rubrica-evaluacion.md) |
