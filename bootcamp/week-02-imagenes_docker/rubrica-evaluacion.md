# Rúbrica de evaluación — Semana 02

> Imágenes y Dockerfile. Se aprueba con un **mínimo del 70 % en cada evidencia**, no en el promedio.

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
| 📦 Producto | 30% | Proyecto: API optimizada y sin root |

## 🧠 Conocimiento (30%)

**Quiz**: 10 preguntas, 10 minutos, mínimo 70 %.

| Tema | Qué se pregunta | Dónde se estudia |
|---|---|---|
| Anatomía de una imagen | Capas, manifiesto, borrados y copy-on-write | [Teoría 01](1-teoria/01-anatomia-imagen.md) |
| Dockerfile básico | Qué actúa al construir y qué al arrancar | [Teoría 02](1-teoria/02-dockerfile-basico.md), [práctica 01](2-practicas/01-primera-imagen.md) |
| Arranque y señales | `ENTRYPOINT`, `CMD`, PID 1 y códigos de salida | [Teoría 03](1-teoria/03-arranque-usuario-y-salud.md), [práctica 02](2-practicas/02-variables-y-senales.md) |
| Configuración y seguridad | `ARG`, `ENV`, secretos, `USER` y salud | [Teoría 03](1-teoria/03-arranque-usuario-y-salud.md) |
| Contexto de build | Qué entra, qué no y cómo comprobarlo | [Teoría 04](1-teoria/04-contexto-de-build.md), [práctica 03](2-practicas/03-contexto-y-dockerignore.md) |
| Caché y orden | Qué se repite tras un cambio | [Teoría 05](1-teoria/05-capas-y-cache.md), [práctica 05](2-practicas/05-optimizar-python-con-uv.md) |
| Multi-stage e imagen base | Qué se publica y qué base conviene | [Teoría 06](1-teoria/06-multi-stage-e-imagen-base.md), [práctica 04](2-practicas/04-multi-stage-con-go.md) |
| Vocabulario | Los términos de la semana | [Glosario](5-glosario/README.md) |

**Sustentación**: respondes con tu imagen delante. Se valora el razonamiento, no la definición.

1. Un compañero publicó una imagen con una clave dentro y subió otra versión con un `RUN rm`. ¿Qué le dices que haga, en qué orden, y
   cómo le demuestras que su arreglo no bastaba?
2. Elige una línea de tu Dockerfile y muévela dos posiciones. Antes de construir, di qué pasos se repetirán y por qué.
3. Tu servicio tarda diez segundos en parar. ¿Qué dos causas posibles buscas y con qué comando distingues una de otra?
4. Te proponen pasar tu proyecto a `scratch` para ahorrar espacio. ¿Qué preguntas haces antes de contestar?
5. `docker ps` marca tu contenedor como `healthy` y los usuarios dicen que no funciona. ¿Cómo pueden ser ciertas las dos cosas?

## 💪 Desempeño (40%)

| Práctica | Criterio | Puntos |
|---|---|:--:|
| 01 — Primera imagen | Señala qué capas son suyas y cuáles de la base, con un comando | 4 |
| 01 — Primera imagen | Explica por qué reiniciar el contenedor no carga el código nuevo | 4 |
| 02 — Variables y señales | Encuentra un valor pasado por `ARG` y otro por `ENV` sin arrancar la imagen | 4 |
| 02 — Variables y señales | Predice el tiempo y el código de salida de un caso de parada, y lo mide | 4 |
| 03 — Contexto | Recupera de una imagen un archivo que se borró en otra capa | 4 |
| 03 — Contexto | Escribe una lista de permitidos y demuestra que un archivo nuevo no entra | 4 |
| 04 — Multi-stage | Explica por qué falla la imagen de 8 MB y qué aporta distroless | 4 |
| 04 — Multi-stage | Obtiene un archivo de un contenedor sin shell | 4 |
| 05 — Python con uv | Presenta su tabla de medidas y dice a qué cambio se debe cada mejora | 4 |
| 05 — Python con uv | Provoca y resuelve un fallo por lock desactualizado | 4 |
| **Total** | | **40** |

## 📦 Producto (30%)

| Criterio | Puntos |
|---|:--:|
| Construye sin avisos de BuildKit ni de hadolint, con la versión como argumento y como etiqueta OCI (requisitos 1 y 9) | 4 |
| La API responde con el dominio asignado (requisito 2) | 3 |
| Corre con un usuario numérico sin privilegios y no puede escribir en su código (requisito 3) | 4 |
| Está sana según una comprobación que usa solo lo que hay en la imagen (requisito 4) | 3 |
| Para en menos de 2 segundos con código 0 (requisito 5) | 4 |
| Dos etapas: en la final no hay pnpm, dependencias de desarrollo ni archivos sobrantes (requisito 6) | 4 |
| Menos de 10 MB sobre la imagen base (requisito 7) | 2 |
| Cambiar el código o la versión no repite la instalación (requisito 8) | 3 |
| Comentarios que explican el porqué y las tres respuestas del README | 3 |
| **Total** | **30** |

### Penalizaciones

| Situación | Deducción |
|---|:--:|
| Un secreto real en la imagen, en un `ARG`, en un `ENV` o en el repositorio | Grave: Producto a 0 hasta cambiarlo y retirarlo |
| El contenedor corre como root | Grave: −10 |
| Imagen sin versión, o con ❌ `latest` | −5 |
| Instalación que no obedece al lock | −5 |
| `node_modules` en el repositorio o copiado desde tu equipo | −3 |
| No sabes explicar una línea de tu Dockerfile | Esa parte se evalúa como no entregada |
| `TODO` sin resolver en la entrega | −1 por cada uno |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Proyecto — API optimizada](3-proyecto/README.md) | [eBooks gratuitos](4-recursos/ebooks-free/README.md) |
