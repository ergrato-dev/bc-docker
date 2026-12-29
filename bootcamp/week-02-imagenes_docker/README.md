# Semana 02 — Imágenes y Dockerfile

> Hasta ahora ejecutabas imágenes de otros. Esta semana construyes las tuyas y aprendes a distinguir una que funciona de una que
> puedes poner en producción: pequeña, sin root, rápida de reconstruir y sin secretos dentro.

## 🎯 Objetivos de la Semana

Al terminar la semana eres capaz de:

- Explicar de qué piezas está hecha una imagen y por qué borrar un archivo no la adelgaza
- Escribir un Dockerfile con las instrucciones básicas y localizar el paso que falla
- Conseguir que un contenedor pare al instante, y explicar por qué otros tardan diez segundos
- Evitar que un secreto llegue a una imagen, y demostrar dónde queda si llega
- Ordenar un Dockerfile para que cambiar el código no reinstale las dependencias
- Separar construcción y ejecución con multi-stage, y elegir la imagen base con argumentos

## 📋 Prerrequisitos

| Necesitas | Dónde se aprende |
|---|---|
| Ejecutar, publicar, parar y borrar contenedores | [Semana 01, práctica 03](../week-01-fundamentos_docker/2-practicas/03-ciclo-basico-con-nginx.md) |
| Distinguir etiqueta y digest, y leer `docker history` | [Semana 01, práctica 02](../week-01-fundamentos_docker/2-practicas/02-explorar-imagenes.md) |
| Interpretar códigos de salida | [Semana 01, teoría 05](../week-01-fundamentos_docker/1-teoria/05-comandos-esenciales.md) |
| `jq`, `curl` y unos 5 GB libres | [Preparar el entorno](../../docs/setup-entorno.md) |

No necesitas Node, Go, Python, pnpm ni uv en tu equipo: todo se construye en contenedores.

## 🗂️ Estructura de la Semana

```
week-02-imagenes_docker/
├── README.md
├── rubrica-evaluacion.md
├── 0-assets/                      5 diagramas SVG
├── 1-teoria/                      6 archivos, uno por concepto
├── 2-practicas/                   5 prácticas guiadas
├── 3-proyecto/
│   ├── README.md
│   └── starter/                   API en Node, Dockerfile y .dockerignore con TODO
├── 4-recursos/{ebooks-free,videografia,webgrafia}/README.md
└── 5-glosario/README.md
```

## 📝 Contenidos

### Teoría

| # | Archivo | Qué aprendes | Tiempo |
|:--:|---|---|:--:|
| 01 | [Anatomía de una imagen](1-teoria/01-anatomia-imagen.md) | Índice, manifiesto, configuración, capas y copy-on-write | 25 min |
| 02 | [Dockerfile básico](1-teoria/02-dockerfile-basico.md) | Las seis instrucciones, y leer un build y sus errores | 25 min |
| 03 | [Arranque, usuario y salud](1-teoria/03-arranque-usuario-y-salud.md) | `ENTRYPOINT`, señales, `ARG`, `ENV`, `USER` y `HEALTHCHECK` | 30 min |
| 04 | [Contexto de build y .dockerignore](1-teoria/04-contexto-de-build.md) | Qué puede entrar en una imagen y cómo limitarlo | 20 min |
| 05 | [Orden de capas y caché](1-teoria/05-capas-y-cache.md) | Qué se reutiliza y cómo ordenar para aprovecharlo | 20 min |
| 06 | [Multi-stage e imagen base](1-teoria/06-multi-stage-e-imagen-base.md) | Construir en una etapa, publicar otra y elegir la base | 30 min |

### Prácticas

| # | Archivo | Qué haces | Tiempo |
|:--:|---|---|:--:|
| 01 | [Primera imagen](2-practicas/01-primera-imagen.md) | Escribir, construir, ejecutar y romper un Dockerfile | 45 min |
| 02 | [Variables, argumentos y señales](2-practicas/02-variables-y-senales.md) | Encontrar un secreto y medir cuatro formas de parar | 1 h |
| 03 | [Contexto y .dockerignore](2-practicas/03-contexto-y-dockerignore.md) | Recuperar un `.env` borrado y evitar que entre | 45 min |
| 04 | [Multi-stage con Go](2-practicas/04-multi-stage-con-go.md) | Bajar de 490 a 15 MB y ver qué se rompe con 8 | 1 h |
| 05 | [Optimizar Python con uv](2-practicas/05-optimizar-python-con-uv.md) | Medir tamaño y tiempo en cuatro versiones | 1 h |

### Proyecto

[API optimizada y sin root](3-proyecto/README.md): una API REST en Node con pnpm, en dos etapas, sin privilegios, con comprobación de
salud y parada limpia. **2,5 h.**

## ⏱️ Distribución del Tiempo (10 horas)

| Actividad | Horas |
|---|:--:|
| Teoría (6 archivos) | 2.5 |
| Práctica 01 — Primera imagen | 0.75 |
| Práctica 02 — Variables, argumentos y señales | 1 |
| Práctica 03 — Contexto y .dockerignore | 0.75 |
| Práctica 04 — Multi-stage con Go | 1 |
| Práctica 05 — Optimizar Python con uv | 1 |
| Proyecto — API optimizada y sin root | 2.5 |
| Quiz y recursos | 0.5 |
| **Total** | **10** |

Entre todas, las imágenes de la semana son varios gigabytes. Si tu conexión es lenta, descárgalas antes de la sesión.

## 🎩 Trucos y atajos

- **`docker build --check .`** revisa el Dockerfile en un segundo, sin construir.
- **Solo el ID**: `docker build -q .` calla todo y escribe el digest. Sirve para encadenar: `docker run --rm $(docker build -q .)`.
- **Probar un `RUN` antes de escribirlo**: abre la imagen base con `docker run --rm -it node:24.24.0-alpine sh` y prueba ahí. Copia al
  Dockerfile lo que funcione.
- **Parar en una etapa**: `docker build --target build -t debug .` y `docker run --rm -it debug sh` te dejan mirar dentro de la etapa de
  build.
- **Dockerfile sin archivo**: `printf 'FROM alpine:3.25.1\nRUN id\n' | docker build --progress=plain -` prueba una idea sin crear nada.
- **Qué pesa**: `docker history --format '{{.Size}}\t{{.CreatedBy}}' s02-api:1.0.0` señala la línea culpable.

## 📌 Entregables

- La tabla del paso 4 de la [práctica 02](2-practicas/02-variables-y-senales.md), con tus explicaciones
- La tabla de medidas de la [práctica 05](2-practicas/05-optimizar-python-con-uv.md), con tus números
- El [proyecto](3-proyecto/README.md), con su README y `USO-IA.md`
- El quiz de la semana

## ✅ Verificación

Desde la carpeta de tu proyecto:

```bash
docker build -q --build-arg APP_VERSION=1.0.0 -t s02-api:1.0.0 . > /dev/null; echo "código $?"
# código 0
docker image inspect s02-api:1.0.0 --format '{{.Config.User}} {{json .Config.Cmd}}'
# 1000:1000 ["node","src/index.js"]
docker run -d --name s02-api -p 127.0.0.1:3000:3000 s02-api:1.0.0 > /dev/null; sleep 3
docker inspect s02-api --format '{{.State.Health.Status}}'
# healthy
docker stop s02-api > /dev/null; docker inspect s02-api --format '{{.State.ExitCode}}'
# 0
docker rm s02-api > /dev/null
```

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Índice del bootcamp](../README.md) | [Anatomía de una imagen](1-teoria/01-anatomia-imagen.md) |
