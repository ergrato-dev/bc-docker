# Guía de autoría — Bootcamp Docker

Fuente única de cómo se escribe este repositorio. `.github/copilot-instructions.md` solo apunta aquí.
El formato es el de los `bc-*` más recientes (modelo: `bc-github-actions`).

## 📋 Datos

| Dato | Valor |
|---|---|
| Duración | 16 semanas × 10 h = 160 h |
| Entrada | Terminal y Git básicos |
| Salida | Construye, asegura, publica y opera aplicaciones con Docker en un host y en Swarm |
| Prosa | Español, con tuteo |
| Código | Identificadores, archivos de código y commits en inglés; comentarios en español |
| Fuera de alcance | Kubernetes, GitHub Actions avanzado y Prometheus a fondo: tienen bootcamp propio |

<!-- semanas:inicio -->
| Semana | Tema | Estado |
|:--:|---|:--:|
| [01](bootcamp/week-01-fundamentos_docker/README.md) | [Fundamentos de Docker](bootcamp/week-01-fundamentos_docker/README.md) | ✅ |
| [02](bootcamp/week-02-imagenes_docker/README.md) | [Imágenes y Dockerfile](bootcamp/week-02-imagenes_docker/README.md) | ✅ |
| [03](bootcamp/week-03-buildkit/README.md) | [BuildKit: caché, secretos, multiplataforma y bake](bootcamp/week-03-buildkit/README.md) | ✅ |
| 04 | Gestión de contenedores | ⬜ |
| 05 | Redes en Docker | ⬜ |
| 06 | Volúmenes y persistencia | ⬜ |
| 07 | Docker Compose básico | ⬜ |
| 08 | Docker Compose avanzado | ⬜ |
| 09 | Desarrollo con contenedores | ⬜ |
| 10 | Registros y distribución de imágenes | ⬜ |
| 11 | Seguridad en ejecución | ⬜ |
| 12 | Cadena de suministro: escaneo, SBOM y firma | ⬜ |
| 13 | CI/CD con Docker | ⬜ |
| 14 | Producción en un host | ⬜ |
| 15 | Docker Swarm: clúster y servicios | ⬜ |
| 16 | Swarm en producción y proyecto final | ⬜ |
<!-- semanas:fin -->

La tabla vive aquí, en `README.md`, `README_EN.md` y `bootcamp/README.md`: si cambia una, cambian
todas (`scripts/verificar.py` lo comprueba). Una semana pasa a ✅ solo con 10 h de contenido real **y**
este formato.

## 🎓 Una semana

```
week-NN-tema_en_snake_case/
├── README.md
├── rubrica-evaluacion.md
├── 0-assets/                 NN-nombre.svg, todos enlazados
├── 1-teoria/                 NN-tema-en-kebab-case.md
├── 2-practicas/              NN-tema.md; carpeta NN-tema/ con starter/ solo si hay archivos de partida
├── 3-proyecto/README.md      y starter/
├── 4-recursos/{ebooks-free,videografia,webgrafia}/README.md
└── 5-glosario/README.md      A-Z
```

No existe `solution/` en ningún sitio, ni ignorada por git. La solución del proyecto y el banco del
quiz van en el repositorio privado del instructor.

### README, secciones en orden

1. `# Semana NN — Tema` y una cita de 2-3 líneas que diga para qué sirve la semana
2. `## 🎯 Objetivos de la Semana`
3. `## 📋 Prerrequisitos` — tabla *Necesitas | Dónde se aprende*, con enlaces
4. `## 🗂️ Estructura de la Semana`
5. `## 📝 Contenidos` — `### Teoría`, `### Prácticas`, `### Proyecto`, con lo que aprende y el tiempo
6. `## ⏱️ Distribución del Tiempo (10 horas)` — la tabla suma 10 exactas
7. `## 🎩 Trucos y atajos` — lo que ahorra tiempo de verdad, sin repetir la teoría
8. `## 📌 Entregables`
9. `## ✅ Verificación` — comandos que prueban que la semana está hecha
10. `## 🔗 Navegación`

### Teoría

Un concepto por archivo, 200-300 líneas como referencia; nunca relleno para llegar.

`🎯 Objetivos` → `1. Qué problema resuelve` → `2. Cómo funciona` → `3. Cómo se usa` →
`4. Antipatrones` (tabla *Antipatrón | Por qué duele | En su lugar*) → `✅ Checklist de Verificación`.
Lo que dependa de la versión se marca: `verificado con Docker 29.10.2, diciembre de 2026`.

### Prácticas

`🎯 Qué vas a conseguir` → `📋 Antes de empezar` → pasos → `✅ Resultado` →
`🧯 Si algo sale mal` (tabla *Síntoma | Causa | Solución*) → `🧹 Limpieza`.

Cada paso lleva **Por qué**, **Comando** y **Verifica**. Toda verificación se puede ejecutar y su salida
esperada va comentada debajo. Aviso antes de cualquier comando destructivo. La limpieza borra solo lo que
creó la práctica, por nombre: nunca `docker system prune` ni `docker rm -f $(docker ps -aq)`.

### Proyecto

`🎯 Objetivo` → `📦 Qué construyes` → `✅ Requisitos verificables` → `🎨 Criterios de calidad` →
`💡 Adaptación a tu dominio` → `🚦 Cómo entregarlo` → `🧯 Errores comunes` → `🔗 Navegación`.

- El dominio lo asigna el instructor.
- Solo se exige lo que el aprendiz pueda explicar, hacer y demostrar por su cuenta.
- `starter/` es el punto de partida, con `TODO N` numerados; nunca la solución.

### Rúbrica

`📊 Distribución de Evidencias` → `🧠 Conocimiento (30%)` → `💪 Desempeño (40%)` →
`📦 Producto (30%)` → `### Penalizaciones`. Mínimo 70 % en cada evidencia, no en el promedio.

Conocimiento: el quiz (10 preguntas, 10 minutos) con la tabla de temas que evalúa, y 5 preguntas de
sustentación sin respuesta publicada. La rúbrica no dice dónde está el banco.

### Recursos

Ningún video publicado hace más de un año. Su fecha (`uploadDate` de la página) se comprueba y va en la
tabla. Si no hay uno reciente que valga la pena, se dice y se enlaza documentación oficial.

### Navegación al pie

Todo archivo termina con la tabla `← Anterior | Siguiente →`. Orden: README → teoría → prácticas →
proyecto → rúbrica → recursos → glosario → semana siguiente. Si la siguiente aún no está publicada,
enlaza al índice.

## 🗣️ Reglas de stack

| Regla | Prohibido |
|---|---|
| Versión exacta en todo lo ejecutable; se toma de `docs/stack-versions.md` | `:latest`, imagen sin tag |
| Ninguna versión con menos de 7 días publicada | — |
| Python con uv: `pyproject.toml`, `uv.lock`, `uv sync --locked` | `pip install`, `requirements.txt` |
| Node con pnpm | `npm`, `npx` |
| PostgreSQL, con `COMMENT ON` en toda tabla y columna | MySQL, MariaDB |
| Valkey para caché y colas | Redis, ni como mención |
| `docker compose` y `compose.yaml`, sin clave `version:` | `docker-compose` |
| Tuteo | voseo |

Un antipatrón se puede citar si la línea lleva ❌ o `<!-- antipatron -->`; dentro de un bloque de
código, `# antipatron`.

## 🔐 Reglas de seguridad

1. Puertos publicados en `127.0.0.1` salvo que el ejercicio trate de exponerlos.
2. Ningún secreto en `ENV`, `ARG`, la imagen o el repositorio. Las contraseñas de laboratorio valen
   `cambiame` y se dice.
3. Imágenes propias sin root. `privileged` solo en el laboratorio de Swarm, con su aviso.
4. Montar `docker.sock` equivale a dar root en el host: se avisa siempre, también con `:ro`.
5. Actions por SHA de 40 caracteres con el tag en comentario, `permissions:` mínimos, `ubuntu-24.04`.
6. Herramientas por imagen con tag o binario con checksum. Nunca `curl … | sh`. <!-- antipatron -->
7. Trivy: nunca `0.69.4` ni `trivy-action` por tag (compromiso de marzo de 2026).

## 🎨 SVG

Tema oscuro sin degradados: fondo `#0d1117`, cajas `#161b22`, borde `#30363d`, texto `#f0f6fc`,
secundario `#8b949e`, principal `#2496ed`, claro `#79c0ff`, bien `#3fb950`, aviso `#e3b341`,
fallo `#f85149`, secretos `#d2a8ff`. `viewBox`, `role="img"` y `<title>`. Cada SVG explica un
mecanismo; ninguno de adorno. Sin arte ASCII, salvo árboles de carpetas.

## 🤖 Flujo por semana

1. Versiones en `docs/stack-versions.md`.
2. Escribir y **ejecutar en Docker** cada práctica y la solución del proyecto. No se inventan salidas,
   flags ni campos.
3. `git add`, bloques `uso-ia`, `python3 scripts/verificar.py` en verde.
4. ✅ en las cuatro tablas y línea en `CHANGELOG.md`.
5. Commit y push: `feat(week-NN): …` en inglés.

<!-- uso-ia:inicio -->
## Uso de IA e integridad académica

- Toda semana nueva lleva el aviso de uso de IA en el proyecto y en la rúbrica, antes del primer `##`.
  Copia el bloque `uso-ia` de una semana existente y ajusta los enlaces.
- La norma está en `docs/uso-de-ia.md`. No la contradigas en enunciados ni rúbricas.
<!-- uso-ia:fin -->
