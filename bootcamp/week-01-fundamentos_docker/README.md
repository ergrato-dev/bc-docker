# Semana 01 — Fundamentos de Docker

> Empiezas de cero. Esta semana instalas Docker, entiendes qué es de verdad un contenedor y terminas con un entorno
> de cuatro servicios que levantas y borras con dos scripts escritos por ti. Todo lo demás del bootcamp se apoya aquí.

## 🎯 Objetivos de la Semana

Al terminar la semana eres capaz de:

- Explicar qué problema resuelven los contenedores y cuándo no son la herramienta adecuada
- Diferenciar un contenedor de una máquina virtual por lo que comparten con el host
- Describir el camino de un `docker run` y usarlo para localizar un fallo
- Instalar una versión concreta de Docker y explicar el riesgo del grupo `docker`
- Llevar un contenedor por todo su ciclo de vida y decir qué se conserva en cada paso
- Distinguir una etiqueta de un digest
- Diagnosticar un contenedor que falla con un método, no probando al azar

## 📋 Prerrequisitos

| Necesitas | Dónde se aprende |
|---|---|
| Moverte por una terminal: `cd`, `ls`, `cat`, tuberías | [The Unix Shell](https://swcarpentry.github.io/shell-novice/) |
| Git básico: clonar, commit y push | [Pro Git, en español](https://git-scm.com/book/es/v2) |
| Linux, macOS, o Windows 11 con WSL2; 8 GB de RAM y 40 GB libres | [Preparar el entorno](../../docs/setup-entorno.md) |

No necesitas saber nada de Docker.

## 🗂️ Estructura de la Semana

```
week-01-fundamentos_docker/
├── README.md
├── rubrica-evaluacion.md
├── 0-assets/                      5 diagramas SVG
├── 1-teoria/                      5 archivos, uno por concepto
├── 2-practicas/                   5 prácticas guiadas
├── 3-proyecto/
│   ├── README.md
│   └── starter/                   up.sh, down.sh, web/ y db/
├── 4-recursos/{ebooks-free,videografia,webgrafia}/README.md
└── 5-glosario/README.md
```

## 📝 Contenidos

### Teoría

| # | Archivo | Qué aprendes | Tiempo |
|:--:|---|---|:--:|
| 01 | [Qué problema resuelven los contenedores](1-teoria/01-introduccion-contenedores.md) | Imagen y contenedor, qué garantizan y qué no | 25 min |
| 02 | [Contenedor frente a máquina virtual](1-teoria/02-docker-vs-vm.md) | Kernel compartido, namespaces y cgroups | 30 min |
| 03 | [Arquitectura de Docker](1-teoria/03-arquitectura-docker.md) | CLI, dockerd, containerd, runc, registros y OCI | 30 min |
| 04 | [Instalación](1-teoria/04-instalacion.md) | Linux, WSL2 y macOS, el grupo `docker` y su riesgo | 30 min |
| 05 | [Comandos esenciales](1-teoria/05-comandos-esenciales.md) | Ciclo de vida, códigos de salida y limpieza por nombre | 35 min |

### Prácticas

| # | Archivo | Qué haces | Tiempo |
|:--:|---|---|:--:|
| 01 | [Primer contenedor](2-practicas/01-primer-contenedor.md) | Ejecutar, encontrar lo que terminó y trabajar dentro | 45 min |
| 02 | [Explorar imágenes](2-practicas/02-explorar-imagenes.md) | Configuración, capas, y etiqueta frente a digest | 45 min |
| 03 | [Ciclo básico con nginx](2-practicas/03-ciclo-basico-con-nginx.md) | Publicar, leer logs, parar, borrar y recrear | 1 h |
| 04 | [Aislamiento por dentro](2-practicas/04-aislamiento-por-dentro.md) | PID, hostname, archivos, red y límite de memoria | 1 h |
| 05 | [Diagnosticar contenedores](2-practicas/05-diagnosticar-contenedores.md) | Seis averías y un método para resolverlas | 1 h |

### Proyecto

[Entorno de desarrollo multiservicio](3-proyecto/README.md): nginx, PostgreSQL, Valkey y Adminer en una red propia, con un
script que lo levanta y otro que lo borra. **2,5 h.**

## ⏱️ Distribución del Tiempo (10 horas)

| Actividad | Horas |
|---|:--:|
| Teoría (5 archivos) | 2.5 |
| Práctica 01 — Primer contenedor | 0.75 |
| Práctica 02 — Explorar imágenes | 0.75 |
| Práctica 03 — Ciclo básico con nginx | 1 |
| Práctica 04 — Aislamiento por dentro | 1 |
| Práctica 05 — Diagnosticar contenedores | 1 |
| Proyecto — Entorno multiservicio | 2.5 |
| Quiz y recursos | 0.5 |
| **Total** | **10** |

La instalación puede alargarse según tu equipo. Hazla antes de la primera sesión.

## 🎩 Trucos y atajos

- **Autocompletado**: `docker completion bash` (o `zsh`) imprime el script que completa comandos y nombres de contenedor con
  Tab. Los paquetes oficiales de Linux ya lo instalan para bash.
- **IDs a medias**: donde Docker pide un ID bastan los primeros caracteres, mientras no haya otro que empiece igual.
- **`docker inspect` con `jq`**: `docker inspect s01-web | jq '.[0].State'` sirve para explorar cuando no sabes cómo se llama el
  campo que buscas.
- **Columnas a tu gusto**: `docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'` cabe en cualquier terminal.
- **`--init`**: si un contenedor de laboratorio tarda 10 segundos en parar, créalo con esta opción y parará al instante.
- **Salir sin parar**: en una sesión `-it`, Ctrl+P y después Ctrl+Q te desconecta y deja el contenedor en marcha.

## 📌 Entregables

- Docker instalado: servidor 29 o superior y Compose 5 o superior
- `diagnostico.md` de la [práctica 05](2-practicas/05-diagnosticar-contenedores.md)
- El [proyecto](3-proyecto/README.md), con su README y `USO-IA.md`
- El quiz de la semana

## ✅ Verificación

```bash
docker version --format '{{.Client.Version}} {{.Server.Version}}'
# 29.10.2 29.10.2
docker compose version --short
# 5.8.1
```

Desde la carpeta de tu proyecto:

```bash
./up.sh > /dev/null; echo "código $?"
# código 0
docker ps -q --filter name=s01- | wc -l
# 4
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/
# 200
./down.sh > /dev/null
docker ps -aq --filter name=s01- | wc -l
# 0
```

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Índice del bootcamp](../README.md) | [Qué problema resuelven los contenedores](1-teoria/01-introduccion-contenedores.md) |
