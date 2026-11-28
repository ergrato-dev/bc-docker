# 🐳 Semana 10: Swarm en Producción

<p align="center">
  <img src="0-assets/week-10-header.svg" alt="Semana 10 - Swarm en Producción" width="600">
</p>

## 🎯 Objetivos de Aprendizaje

Al finalizar esta semana, serás capaz de:

- ✅ Desplegar aplicaciones multi-servicio con `docker stack deploy`
- ✅ Gestionar secrets y configs del clúster, incluida su rotación
- ✅ Actualizar sin cortar el servicio y volver atrás automáticamente si algo falla
- ✅ Decidir dónde corre cada servicio con constraints, preferencias y recursos
- ✅ Operar el clúster: mantenimiento de nodos, copias de seguridad, autolock
- ✅ Saber cuándo Swarm se queda corto y conviene Kubernetes

---

## 📚 Requisitos Previos

Antes de comenzar esta semana, debes:

- ✅ Completar la Semana 09 (Docker Swarm: clúster y servicios)
- ✅ Tener el laboratorio de 3 nodos del [ejercicio 01 de la semana 09](../week-09-docker_swarm/2-ejercicios/01-laboratorio-cluster/README.md)
- ✅ Tener el proyecto SecureShop de la semana 08 (se despliega en el proyecto final)

---

## 🗂️ Estructura de la Semana

```
week-10-swarm_produccion/
├── README.md                    # Este archivo
├── rubrica-evaluacion.md        # Criterios de evaluación y certificación
├── 0-assets/                    # Diagramas SVG
├── 1-teoria/
│   ├── 01-stacks.md
│   ├── 02-secrets-configs.md
│   ├── 03-rolling-updates.md
│   ├── 04-placement-recursos.md
│   └── 05-operacion-cluster.md
├── 2-ejercicios/
│   ├── 01-primer-stack/
│   ├── 02-secrets-rolling-updates/
│   └── 03-placement-operacion/
├── 3-proyecto/                  # Proyecto final del bootcamp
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

| #   | Tema                            | Duración | Archivo                                                      |
| --- | ------------------------------- | -------- | ------------------------------------------------------------ |
| 1   | Stacks: Compose en el Clúster   | 20 min   | [01-stacks.md](1-teoria/01-stacks.md)                        |
| 2   | Secrets y Configs del Clúster   | 15 min   | [02-secrets-configs.md](1-teoria/02-secrets-configs.md)      |
| 3   | Rolling Updates y Rollback      | 20 min   | [03-rolling-updates.md](1-teoria/03-rolling-updates.md)      |
| 4   | Placement y Recursos            | 20 min   | [04-placement-recursos.md](1-teoria/04-placement-recursos.md) |
| 5   | Operación del Clúster           | 20 min   | [05-operacion-cluster.md](1-teoria/05-operacion-cluster.md)  |

### 💻 Ejercicios Guiados

| #   | Ejercicio                     | Duración | Carpeta                                                                 |
| --- | ----------------------------- | -------- | ----------------------------------------------------------------------- |
| 1   | Primer Stack                  | 45 min   | [01-primer-stack/](2-ejercicios/01-primer-stack/)                       |
| 2   | Secrets y Rolling Updates     | 55 min   | [02-secrets-rolling-updates/](2-ejercicios/02-secrets-rolling-updates/) |
| 3   | Placement y Operación         | 50 min   | [03-placement-operacion/](2-ejercicios/03-placement-operacion/)         |

### 🚀 Proyecto Final del Bootcamp

**SecureShop en Swarm**

Desplegar el stack SecureShop de la semana 08 en un clúster de 3 nodos: secrets del clúster, redes overlay separadas, base de datos fijada a un nodo, actualizaciones sin corte con rollback automático y un runbook de operación.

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
- [ ] Proyecto SecureShop en Swarm con `stack.yml`, scripts y runbook
- [ ] Quiz teórico aprobado (≥70%)

---

## 🧪 Criterios de Evaluación

| Evidencia       | Peso | Criterio                             |
| --------------- | ---- | ------------------------------------ |
| 🧠 Conocimiento | 30%  | Quiz teórico aprobado (≥70%)         |
| 💪 Desempeño    | 40%  | Ejercicios completados correctamente |
| 📦 Producto     | 30%  | Proyecto funcional y documentado     |

📋 [Ver rúbrica detallada y requisitos de certificación](rubrica-evaluacion.md)

---

## 💡 Conceptos Clave

- **Stack**: conjunto de servicios, redes, volúmenes, secrets y configs desplegados desde un archivo Compose
- **Secret / Config**: datos inmutables que Swarm distribuye solo a las tareas que los usan
- **Rolling update**: reemplazo gradual de tareas; `start-first` evita cortes
- **Rollback automático**: `failure_action: rollback` vuelve a la versión anterior si la nueva falla
- **Placement**: constraints (obligatorio) y preferencias (reparto) para decidir el nodo
- **Reservas**: recursos que el scheduler garantiza; sin nodo que las cumpla, la tarea queda `Pending`
- **Autolock**: cifra las claves del clúster en reposo; el manager necesita una clave al reiniciar

---

## 🎓 Certificación del Bootcamp

Al completar esta semana y el proyecto final, habrás terminado el **Bootcamp Docker Zero to Hero**.

### Próximos Pasos

- 🚀 **Bootcamp Kubernetes**: cuando la escala o el ecosistema lo pidan
- 📜 **Certificaciones**: Docker Certified Associate (DCA), que incluye Swarm
- 💼 **Portfolio**: usa SecureShop en Swarm como evidencia

---

## 🔗 Navegación

| ⬅️ Anterior                                    | 🏠 Inicio                   | Siguiente ➡️    |
| ---------------------------------------------- | --------------------------- | --------------- |
| [Semana 09](../week-09-docker_swarm/README.md) | [Bootcamp](../../README.md) | 🎓 ¡Completado! |

---

## 📚 Recursos Adicionales

- [Deploy a stack to a swarm](https://docs.docker.com/engine/swarm/stack-deploy/)
- [Manage sensitive data with Docker secrets](https://docs.docker.com/engine/swarm/secrets/)
- [Store configuration data using Docker Configs](https://docs.docker.com/engine/swarm/configs/)
- [Administer and maintain a swarm](https://docs.docker.com/engine/swarm/admin_guide/)
- [Compose Deploy Specification](https://docs.docker.com/reference/compose-file/deploy/)
