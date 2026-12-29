# BuildKit y buildx

> `docker build` no construye: pide. Quién construye, con qué caché y dónde deja el resultado depende del builder, y saberlo explica la
> mitad de los «en mi máquina funciona» de un build.

![La CLI pide el build a un builder; el driver decide dónde corre BuildKit y adónde va el resultado](../0-assets/01-cliente-builder-salida.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Distinguir BuildKit, buildx, builder y driver
- Explicar por qué unas etapas corren a la vez y otras no corren
- Decir qué builder usas y qué trae Docker 29 por defecto
- Crear un builder aparte, con versión fijada, sin cambiar el tuyo
- Elegir adónde va el resultado: tus imágenes, un registro o una carpeta

## 1. Qué problema resuelve

El constructor original de Docker ejecutaba el Dockerfile de arriba abajo, un paso detrás de otro, y dejaba el resultado en el mismo
equipo. Para una imagen pequeña bastaba. Se quedaba corto en cuatro cosas:

- dos etapas independientes esperaban una a la otra
- no había dónde poner una contraseña que no acabara en la imagen
- cada cambio en las dependencias descargaba todo otra vez
- solo construía para la arquitectura de la máquina

**BuildKit** es el motor que lo reemplazó. Lo usas desde la semana 01 sin configurar nada. Esta semana usas lo que trae.

## 2. Cómo funciona

### Cuatro nombres

| Nombre | Qué es |
|---|---|
| **BuildKit** | El motor: recibe un grafo de pasos, los ejecuta y guarda su caché |
| **buildx** | El cliente: el plugin de la CLI que habla con BuildKit. `docker build` lo usa por debajo |
| **Builder** | Una instancia de BuildKit a la que puedes pedir trabajo. Cada uno tiene su caché |
| **Driver** | Cómo y dónde corre un builder: dentro del motor, en un contenedor, en otra máquina |

### El grafo

BuildKit no recorre el Dockerfile: lo traduce a un grafo en el que cada paso dice de cuáles depende. Después busca el camino desde el
resultado que pediste hacia atrás.

```dockerfile
FROM alpine:3.25.1 AS a
RUN sleep 4 && echo a > /a

FROM alpine:3.25.1 AS b
RUN sleep 4 && echo b > /b

FROM alpine:3.25.1 AS unused
RUN sleep 60

FROM alpine:3.25.1
COPY --from=a /a /
COPY --from=b /b /
```

Sumando los `sleep` serían 68 segundos. Tarda menos de 5:

| Etapa | Qué pasa | Por qué |
|---|---|---|
| `a` y `b` | Corren a la vez | Ninguna depende de la otra |
| `unused` | No corre | Nadie copia nada de ella |
| La final | Espera a las dos | Sus `COPY` las necesitan |

De aquí salen dos consecuencias prácticas:

- **Separar en etapas acelera.** Compilar el frontend y el backend en dos etapas los pone en paralelo.
- **Una etapa que nadie usa no se comprueba.** Si pones las pruebas en una etapa `test` y nadie la pide, no se ejecutan. Hay que
  construirla con `--target test`.

El Dockerfile es solo una forma de escribir ese grafo. `docker buildx bake`, que verás en la [teoría 05](05-bake.md), junta varios en
uno.

### Los drivers

| Driver | Dónde corre BuildKit | Cuándo |
|---|---|---|
| `docker` | Dentro del motor de Docker | El de siempre: no se crea ni se mantiene |
| `docker-container` | En un contenedor propio | Versión de BuildKit fijada, caché aislada, integración continua |
| `kubernetes` y `remote` | En un clúster o en otra máquina | Equipos con servidores de build. Fuera de esta semana |

### Qué hay por defecto en Docker 29

```bash
docker buildx ls
# NAME/NODE     DRIVER/ENDPOINT   STATUS    BUILDKIT   PLATFORMS
# default*      docker
#  \_ default    \_ default       running   v0.35.2    linux/amd64 (+4)
```

Un solo builder, `default`, con el driver `docker`. El asterisco marca el que se usa si no dices otra cosa.

Muchas guías empiezan con «crea un builder, porque el de Docker no exporta caché ni construye para varias plataformas». Era verdad con
el almacén de imágenes antiguo. Las instalaciones nuevas de Docker 29 usan el de **containerd**, y con él el builder `default` hace las
dos cosas. Compruébalo en tu equipo:

```bash
docker info --format '{{.DriverStatus}}'
# [[driver-type io.containerd.snapshotter.v1]]
```

Si no aparece `containerd`, tu motor viene de una versión anterior y conserva el almacén antiguo. En la
[teoría 04](04-multiplataforma.md#el-almacén-de-imágenes) está qué hacer.

### Adónde va el resultado

Construir y guardar son dos cosas. Con el driver `docker` no se nota, porque BuildKit vive donde viven tus imágenes. Con
`docker-container`, sí:

```
WARNING: No output specified with docker-container driver. Build result will only remain in the build cache.
To push result image into registry use --push or to load image into docker use --load
```

El build terminó bien y `docker image ls` no enseña nada. No es un fallo: no dijiste dónde lo querías.

| Opción | Resultado |
|---|---|
| `--load` | En tus imágenes, listo para `docker run` |
| `--push` | En el registro de la etiqueta |
| `--output type=local,dest=out` | Los archivos de la etapa final, en una carpeta |

La tercera convierte a BuildKit en una herramienta para compilar: una etapa final `FROM scratch` con un binario y `--output` lo deja en
tu disco sin que haya imagen.

## 3. Cómo se usa

### Un builder aparte

```bash
docker buildx create --name s03-builder --driver docker-container \
  --driver-opt image=moby/buildkit:v0.35.2 --bootstrap
docker buildx build --builder s03-builder --load -t app:1 .
docker buildx rm s03-builder
```

- `--driver-opt image=` fija la versión. Sin ella se usa una etiqueta móvil, y un mismo proyecto se construye con motores distintos según
  el día.
- `--bootstrap` lo arranca ya, en lugar de esperar al primer build.
- Sin `--use`, tu builder por defecto no cambia. Se elige con `--builder` en cada comando.
- `buildx rm` borra el contenedor y también su caché.

Un builder recién creado no conoce nada: ni tus imágenes base ni tus pasos anteriores. Es justo lo que se encuentra un servidor de
integración continua, y por eso sirve para ensayarlo.

### Leer un build

```bash
docker build --progress=plain -t app:1 . 2>&1 | less
```

Cada paso lleva un número (`#12`) y su etapa entre corchetes. Los números no van en orden de Dockerfile, y las líneas de dos pasos
paralelos salen mezcladas. Sigue un paso por su número: `grep '^#12 '`.

### El registro de builds

BuildKit recuerda los builds que hiciste, también los fallidos:

```bash
docker buildx history ls | head -3
docker buildx history logs          # la salida completa del último
docker buildx history inspect       # argumentos, imágenes base y procedencia
```

Se usa en la [práctica 05](../2-practicas/05-hadolint-y-build-checks.md) para depurar y en la
[práctica 02](../2-practicas/02-secreto-de-build.md) para descubrir que guarda más de lo que parece.

### La limpieza

BuildKit borra lo menos usado cuando la caché crece demasiado. Los límites se ven con `docker buildx inspect`, en `GC Policy`. Si
necesitas espacio ya, borra por antigüedad y no todo:

```bash
docker buildx prune --filter until=720h     # lo que no se usa hace 30 días. Pide confirmación
```

La caché es de todo el equipo, no de un proyecto: vaciarla hace lentos los builds de los demás.

Verificado con Docker 29.10.2, buildx 0.39.1 y BuildKit 0.35.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Crear un builder por costumbre | Pierdes la caché del tuyo y hay que cargar cada imagen | `default`, salvo que necesites aislar o fijar versión |
| `buildx create --use` en el equipo de otro | Sus imágenes «desaparecen»: se quedan en el builder nuevo | `--builder` en cada comando |
| Builder sin versión de BuildKit | Cambia solo, y nadie sabe por qué falla hoy | `--driver-opt image=moby/buildkit:v0.35.2` |
| Pruebas en una etapa que nadie pide | Parece que se ejecutan y nunca corren | `--target test` explícito |
| Vaciar la caché ante cualquier problema | El siguiente build tarda minutos y el problema sigue | Encontrar el paso y repetir solo ese |

## ✅ Checklist de Verificación

- [ ] Sé qué parte es BuildKit y cuál buildx
- [ ] Sé predecir qué etapas corren a la vez y cuáles no corren
- [ ] Sé qué builder usa mi equipo y con qué driver
- [ ] Sé por qué una imagen puede construirse y no aparecer en `docker image ls`
- [ ] Sé crear y borrar un builder sin tocar el que tenía
- [ ] Sé recuperar la salida de un build que ya terminó

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Semana 03](../README.md) | [Cache mounts y caché externa](02-cache-mounts-y-cache-externa.md) |
