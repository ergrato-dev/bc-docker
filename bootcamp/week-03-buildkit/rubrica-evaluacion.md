# Rúbrica de evaluación — Semana 03

> BuildKit: caché, secretos, multiplataforma y bake. Se aprueba con un **mínimo del 70 % en cada evidencia**, no en el promedio.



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
| 📦 Producto | 30% | Proyecto: dos servicios con bake |

## 🧠 Conocimiento (30%)

**Quiz**: 10 preguntas, 10 minutos, mínimo 70 %.

| Tema | Qué se pregunta | Dónde se estudia |
|---|---|---|
| BuildKit y builders | Grafo, drivers y adónde va el resultado | [Teoría 01](1-teoria/01-buildkit-y-buildx.md) |
| Caché | Capas, cache mounts, caché externa y `mode` | [Teoría 02](1-teoria/02-cache-mounts-y-cache-externa.md), [práctica 01](2-practicas/01-cache-mount-con-uv.md) |
| Secretos y SSH | Dónde queda cada clave y cómo prestarla | [Teoría 03](1-teoria/03-secretos-y-ssh.md), [práctica 02](2-practicas/02-secreto-de-build.md) |
| Multiplataforma | Emulación, compilación cruzada e índice | [Teoría 04](1-teoria/04-multiplataforma.md), [práctica 03](2-practicas/03-multiplataforma-con-go.md) |
| Bake | Targets, variables, `matrix` y precedencia | [Teoría 05](1-teoria/05-bake.md), [práctica 04](2-practicas/04-bake-dos-imagenes.md) |
| Calidad y depuración | Qué ve cada linter y cómo aislar un fallo | [Teoría 06](1-teoria/06-calidad-y-depuracion.md), [práctica 05](2-practicas/05-hadolint-y-build-checks.md) |
| Vocabulario | Los términos de la semana | [Glosario](5-glosario/README.md) |

**Sustentación**: respondes con tu repositorio delante. Se valora el razonamiento, no la definición.

1. Tu build tarda un minuto en tu equipo y ocho en el servidor de integración. ¿Qué compruebas primero, y qué parte de esa diferencia no
   arregla la caché externa?
2. Un compañero dice que su `ARG` con el token es seguro porque solo está en la primera etapa. ¿Qué comandos ejecutas delante de él?
3. Elige un `RUN` de tu `api/Dockerfile` y pásalo a la etapa final. Antes de construir, di qué plataforma falla, en qué paso y con qué
   mensaje.
4. Tu imagen de arm64 aparece en el índice. ¿Qué has demostrado con eso y qué te falta para recomendarla a un cliente?
5. Hay que publicar una tercera imagen, casi igual a la sonda. ¿Qué cambias en tu `docker-bake.hcl` y cuándo dejarías de usar `matrix`?

## 💪 Desempeño (40%)

| Práctica | Criterio | Puntos |
|---|---|:--:|
| 01 — Cache mount | Presenta su tabla y explica por qué se prepararon menos paquetes | 4 |
| 01 — Cache mount | Construye en un builder vacío sin repetir la instalación | 4 |
| 02 — Secreto | Encuentra una clave pasada por `ARG` en una etapa que no se publica | 4 |
| 02 — Secreto | Demuestra que el secreto montado no quedó, y explica por qué rotarlo no repite el paso | 4 |
| 03 — Multiplataforma | Explica el `exec format error` de `/bin/sh` y cómo lo evita su Dockerfile | 4 |
| 03 — Multiplataforma | Demuestra la arquitectura de un binario sin ejecutarlo y lee el índice | 4 |
| 04 — Bake | Predice con `--print` qué se construirá al cambiar una variable | 4 |
| 04 — Bake | Añade una imagen a la `matrix` y señala el paso compartido | 4 |
| 05 — Lint | Corrige el Dockerfile heredado y defiende la regla que ignora | 4 |
| 05 — Lint | Localiza un fallo con `history logs` y `--target` | 4 |
| **Total** | | **40** |

## 📦 Producto (30%)

| Criterio | Puntos |
|---|:--:|
| Lint limpio con las dos herramientas, y un aviso detiene el build (requisito 1) | 3 |
| Un comando construye las dos imágenes para dos plataformas (requisito 2) | 4 |
| Las bibliotecas de arm64 son de arm64 (requisito 3) | 4 |
| La API está sana y sin root, y la sonda distingue éxito de fallo (requisito 4) | 3 |
| El sello es auténtico, la clave no aparece y sin ella no se construye (requisitos 5 y 6) | 5 |
| Las tres cachés funcionan (requisitos 7, 8 y 9) | 5 |
| Bake sin repetición: versión única y validada, y target heredado | 3 |
| Comentarios que explican el porqué y las tres respuestas del README | 3 |
| **Total** | **30** |

### Penalizaciones

| Situación | Deducción |
|---|:--:|
| Una clave real en la imagen, en un `ARG`, en el archivo de bake o en el repositorio | Grave: Producto a 0 hasta cambiarla y retirarla |
| `seal_key.txt` o `.buildcache/` en el repositorio | −5 |
| Un contenedor corre como root | −5 |
| Imagen sin versión, o con ❌ `latest` | −5 |
| El build necesita emulación para funcionar | −5 |
| Reglas de lint ignoradas sin razón escrita | −2 por cada una |
| No sabes explicar una línea de tus archivos | Esa parte se evalúa como no entregada |
| `TODO` sin resolver en la entrega | −1 por cada uno |

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Proyecto — Dos servicios con bake](3-proyecto/README.md) | [eBooks gratuitos](4-recursos/ebooks-free/README.md) |
