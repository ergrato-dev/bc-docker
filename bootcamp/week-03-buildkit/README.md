# Semana 03 — BuildKit: caché, secretos, multiplataforma y bake

> Ya sabes escribir un buen Dockerfile. Esta semana construyes como lo hace un equipo: sin descargar dos veces lo mismo, sin dejar claves
> en la imagen, para más de una arquitectura y con un solo comando.

## 🎯 Objetivos de la Semana

Al terminar la semana eres capaz de:

- Explicar qué hace BuildKit con tu Dockerfile y qué builder estás usando
- Elegir entre caché de capas, cache mount y caché externa según lo que cambió
- Usar una clave durante el build y demostrar que no quedó en ningún sitio
- Construir para amd64 y arm64 sin emular nada
- Describir varias imágenes en un `docker-bake.hcl` sin repetirte
- Hacer que un Dockerfile defectuoso no se construya, y depurar el que falla

## 📋 Prerrequisitos

| Necesitas | Dónde se aprende |
|---|---|
| Ordenar un Dockerfile para aprovechar la caché | [Semana 02, teoría 05](../week-02-imagenes_docker/1-teoria/05-capas-y-cache.md) |
| Escribir un multi-stage | [Semana 02, teoría 06](../week-02-imagenes_docker/1-teoria/06-multi-stage-e-imagen-base.md) |
| Saber por qué borrar un archivo no lo quita de la imagen | [Semana 02, práctica 03](../week-02-imagenes_docker/2-practicas/03-contexto-y-dockerignore.md) |
| Generar un `uv.lock` desde un contenedor | [Semana 02, práctica 05](../week-02-imagenes_docker/2-practicas/05-optimizar-python-con-uv.md) |
| `jq`, `curl` y unos 5 GB libres | [Preparar el entorno](../../docs/setup-entorno.md) |

No necesitas una máquina arm64 ni instalar emuladores.

## 🗂️ Estructura de la Semana

```
week-03-buildkit/
├── README.md
├── rubrica-evaluacion.md
├── 0-assets/                      5 diagramas SVG
├── 1-teoria/                      6 archivos, uno por concepto
├── 2-practicas/                   5 prácticas guiadas
├── 3-proyecto/
│   ├── README.md
│   └── starter/                   dos servicios, Dockerfile y bake con TODO
├── 4-recursos/{ebooks-free,videografia,webgrafia}/README.md
└── 5-glosario/README.md
```

## 📝 Contenidos

### Teoría

| # | Archivo | Qué aprendes | Tiempo |
|:--:|---|---|:--:|
| 01 | [BuildKit y buildx](1-teoria/01-buildkit-y-buildx.md) | Grafo de build, builders, drivers y salida | 25 min |
| 02 | [Cache mounts y caché externa](1-teoria/02-cache-mounts-y-cache-externa.md) | Tres cachés y cuándo sirve cada una | 25 min |
| 03 | [Secretos y SSH de build](1-teoria/03-secretos-y-ssh.md) | Prestar una clave a un `RUN` sin que quede escrita | 25 min |
| 04 | [Multiplataforma](1-teoria/04-multiplataforma.md) | Emulación, compilación cruzada e índice | 25 min |
| 05 | [Bake](1-teoria/05-bake.md) | Targets, grupos, variables, herencia y `matrix` | 25 min |
| 06 | [Calidad y depuración](1-teoria/06-calidad-y-depuracion.md) | Build checks, hadolint y cómo mirar dentro de un build | 25 min |

### Prácticas

| # | Archivo | Qué haces | Tiempo |
|:--:|---|---|:--:|
| 01 | [Cache mount con uv](2-practicas/01-cache-mount-con-uv.md) | Bajar de 21 a 1,5 s la descarga y estrenar un builder con caché | 1 h |
| 02 | [Secreto de build](2-practicas/02-secreto-de-build.md) | Encontrar una clave filtrada de dos formas y pasarla bien | 45 min |
| 03 | [Multiplataforma con Go](2-practicas/03-multiplataforma-con-go.md) | Compilar para arm64 desde amd64 y leer el índice | 1 h |
| 04 | [Bake con dos imágenes](2-practicas/04-bake-dos-imagenes.md) | De dos targets repetidos a una `matrix` con versión validada | 1 h |
| 05 | [hadolint y build checks](2-practicas/05-hadolint-y-build-checks.md) | Arreglar un Dockerfile heredado y depurar un fallo | 45 min |

### Proyecto

[Dos servicios con bake](3-proyecto/README.md): una API en Python y una sonda en Go, construidas con un comando para dos plataformas, con
caché, un secreto y lint limpio. **2,5 h.**

## ⏱️ Distribución del Tiempo (10 horas)

| Actividad | Horas |
|---|:--:|
| Teoría (6 archivos) | 2.5 |
| Práctica 01 — Cache mount con uv | 1 |
| Práctica 02 — Secreto de build | 0.75 |
| Práctica 03 — Multiplataforma con Go | 1 |
| Práctica 04 — Bake con dos imágenes | 1 |
| Práctica 05 — hadolint y build checks | 0.75 |
| Proyecto — Dos servicios con bake | 2.5 |
| Quiz y recursos | 0.5 |
| **Total** | **10** |

## 🎩 Trucos y atajos

- **Un binario sin imagen**: `docker build --output type=local,dest=out .` deja en `out/` los archivos de la etapa final.
- **Solo tu arquitectura mientras programas**: `docker buildx bake --set '*.platform=linux/amd64'`.
- **Qué pide un Dockerfile ajeno**: `docker build --call=outline .` enseña sus argumentos sin abrirlo.
- **El build que se te escapó**: `docker buildx history logs` recupera la salida del último, aunque fuera con `-q`.
- **Qué va a hacer bake**: `docker buildx bake --print | jq '.target[].tags'` antes de sobrescribir una etiqueta.
- **Repetir solo una etapa**: `--no-cache-filter build` en lugar de `--no-cache`.

## 📌 Entregables

- La tabla del paso 4 de la [práctica 01](2-practicas/01-cache-mount-con-uv.md), con tus números
- La tabla del paso 3 de la [práctica 05](2-practicas/05-hadolint-y-build-checks.md)
- El [proyecto](3-proyecto/README.md), con su README y `USO-IA.md`
- El quiz de la semana

## ✅ Verificación

Desde la carpeta de tu proyecto, con `seal_key.txt` creado:

```bash
docker buildx bake --check 2>&1 | grep -c 'no warnings found'
# 2
docker buildx bake > /dev/null 2>&1; echo "código $?"
# código 0
docker image ls --tree s03-api:1.0.0 | grep -oE 'linux/[a-z0-9]+'
# linux/amd64
# linux/arm64
docker history --no-trunc s03-api:1.0.0 | grep -c cambiame
# 0
docker buildx ls | grep -c s03-builder
# 0
```

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Semana 02 — Glosario](../week-02-imagenes_docker/5-glosario/README.md) | [BuildKit y buildx](1-teoria/01-buildkit-y-buildx.md) |
