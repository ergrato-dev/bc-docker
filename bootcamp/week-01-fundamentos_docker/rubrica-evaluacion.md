# Rúbrica de evaluación — Semana 01

> Fundamentos de Docker. Se aprueba con un **mínimo del 70 % en cada evidencia**, no en el promedio.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## 📊 Distribución de Evidencias

| Evidencia | Peso | Instrumento |
|---|:--:|---|
| 🧠 Conocimiento | 30% | Quiz y preguntas de sustentación |
| 💪 Desempeño | 40% | Prácticas 01 a 05, demostradas en tu equipo |
| 📦 Producto | 30% | Proyecto: entorno multiservicio |

## 🧠 Conocimiento (30%)

**Quiz**: 10 preguntas, 10 minutos, mínimo 70 %.

| Tema | Qué se pregunta | Dónde se estudia |
|---|---|---|
| Imagen y contenedor | Qué se conserva, qué se pierde y qué se comparte | [Teoría 01](1-teoria/01-introduccion-contenedores.md) |
| Aislamiento | Namespaces, cgroups y kernel compartido | [Teoría 02](1-teoria/02-docker-vs-vm.md), [práctica 04](2-practicas/04-aislamiento-por-dentro.md) |
| Arquitectura | Qué pieza hace qué, y qué pieza falló | [Teoría 03](1-teoria/03-arquitectura-docker.md) |
| Nombres de imagen | Registro, etiqueta y digest | [Teoría 03](1-teoria/03-arquitectura-docker.md), [práctica 02](2-practicas/02-explorar-imagenes.md) |
| Instalación y permisos | Grupo `docker`, socket y errores de conexión | [Teoría 04](1-teoria/04-instalacion.md) |
| Ciclo de vida y diagnóstico | Estados, códigos de salida, logs y puertos | [Teoría 05](1-teoria/05-comandos-esenciales.md), [prácticas 03](2-practicas/03-ciclo-basico-con-nginx.md) y [05](2-practicas/05-diagnosticar-contenedores.md) |
| Vocabulario | Los términos de la semana | [Glosario](5-glosario/README.md) |

**Sustentación**: respondes con tu entorno delante. Se valora el razonamiento, no la definición.

1. Un compañero dice que su contenedor «se cierra solo». ¿Qué le preguntas primero, qué comandos ejecutas y qué
   conclusiones distintas sacarías según lo que veas?
2. Tu contenedor corre como `root`. ¿Qué puede hacer ese `root` y qué no? Demuéstralo con dos comandos.
3. ¿Por qué dos de tus contenedores pueden escuchar en el mismo puerto y, sin embargo, no puedes publicar los dos en el 8080?
4. Alguien te entrega `app:1.0` y te asegura que es lo mismo que se probó ayer. ¿Cómo lo compruebas?
5. Señala una línea de tu `up.sh` que podrías quitar sin que falle hoy, y explica en qué situación la echarías de menos.

## 💪 Desempeño (40%)

| Práctica | Criterio | Puntos |
|---|---|:--:|
| 01 — Primer contenedor | Encuentra un contenedor terminado, lee sus logs y su código de salida | 4 |
| 01 — Primer contenedor | Explica por qué un archivo creado en un contenedor no aparece en el siguiente | 4 |
| 02 — Explorar imágenes | Dice qué ejecuta y en qué puerto escucha una imagen sin arrancarla | 4 |
| 02 — Explorar imágenes | Mueve una etiqueta y demuestra con el digest que la imagen es otra | 4 |
| 03 — Ciclo básico con nginx | Publica en `127.0.0.1` y encuentra en los logs un acceso y el motivo de un error | 4 |
| 03 — Ciclo básico con nginx | Predice, antes de ejecutarlo, qué queda tras `stop` y qué queda tras `rm` | 4 |
| 04 — Aislamiento por dentro | Localiza el mismo proceso dentro y fuera, y nombra el namespace que lo explica | 4 |
| 04 — Aislamiento por dentro | Lee el límite de memoria en su cgroup y explica qué pasa al superarlo | 4 |
| 05 — Diagnosticar | `diagnostico.md` completo, con un comando que demuestra cada causa | 4 |
| 05 — Diagnosticar | Diagnostica una avería que no estaba en la práctica, siguiendo las cuatro preguntas | 4 |
| **Total** | | **40** |

## 📦 Producto (30%)

| Criterio | Puntos |
|---|:--:|
| `up.sh` levanta los cuatro servicios y se puede ejecutar dos veces (requisito 1) | 6 |
| Web y Adminer publicados solo en `127.0.0.1`; base y caché sin publicar (requisitos 2 y 3) | 5 |
| Los servicios se encuentran por nombre en la red propia y Adminer muestra tu tabla (requisitos 4 y 8) | 4 |
| La tabla es de tu dominio y todo lleva comentario en la base (requisito 5) | 3 |
| Límites de memoria en los cuatro, justificados con lo que mediste (requisito 6) | 3 |
| La espera tiene un máximo y, si se agota, muestra los logs y termina con código 1 | 3 |
| `down.sh` borra por nombre, sin dejar volúmenes ni redes, y se puede repetir (requisito 7) | 3 |
| Comentarios que explican el porqué y las tres respuestas del README | 3 |
| **Total** | **30** |

### Penalizaciones

| Situación | Deducción |
|---|:--:|
| Contraseña real, tuya o de otra persona, en el repositorio | Grave: Producto a 0 hasta cambiarla y retirarla |
| Borrado global en un script: `prune` o una lista de todos los contenedores | Grave: −10 |
| Imagen sin versión, o con `latest` | −5 |
| Puerto publicado sin `127.0.0.1` | −5 |
| Uso de `--privileged`, o de `docker.sock` montado en un contenedor | −5 |
| No sabes explicar una línea de tus scripts | Esa parte se evalúa como no entregada |
| `TODO` sin resolver en la entrega | −1 por cada uno |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Proyecto — Entorno multiservicio](3-proyecto/README.md) | [eBooks gratuitos](4-recursos/ebooks-free/README.md) |
