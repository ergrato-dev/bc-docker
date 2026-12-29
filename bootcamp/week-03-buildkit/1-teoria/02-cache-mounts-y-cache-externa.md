# Cache mounts y caché externa

> La caché de capas es todo o nada: o vale el paso entero o se repite entero. Los cache mounts guardan lo que hay dentro del paso, y la
> caché externa lleva los pasos a otra máquina.

![La caché de capas guarda pasos completos, el cache mount guarda descargas y la caché externa viaja entre builders](../0-assets/02-tres-caches.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Decir cuál de las tres cachés resuelve un problema concreto
- Añadir un cache mount a la instalación de dependencias
- Elegir `id`, `target` y `sharing` sin mezclar proyectos
- Exportar e importar la caché con una carpeta o con un registro
- Distinguir `mode=min` de `mode=max`

## 1. Qué problema resuelve

En la [semana 02](../../week-02-imagenes_docker/1-teoria/05-capas-y-cache.md) ordenaste el Dockerfile para que cambiar el código no
reinstale las dependencias. Quedan dos casos que el orden no arregla:

1. **Cambia el lock.** Añades un paquete y el `RUN` se repite entero. Medido en la
   [práctica 01](../2-practicas/01-cache-mount-con-uv.md): añadir una dependencia hizo descargar otra vez pandas y numpy, 21 segundos
   para algo que ya estaba en el disco.
2. **Cambia la máquina.** Un servidor de integración continua empieza vacío. Da igual lo bien ordenado que esté: no hay caché que
   reutilizar.

## 2. Cómo funciona

### Cache mount

```dockerfile
RUN --mount=type=cache,id=mi-api-uv,target=/root/.cache/uv \
    uv sync --locked --no-dev
```

Durante ese `RUN`, BuildKit monta una carpeta persistente en `target`. Al terminar la desmonta y la guarda para el próximo build. No
forma parte de ninguna capa: ni pesa en la imagen ni se puede copiar con `COPY --from`.

Es una carpeta de descargas para el **gestor de paquetes**, no para BuildKit. uv mira en ella antes de ir a internet, igual que en tu
equipo. Con el mismo cambio de lock:

| | Paquetes preparados | Tiempo |
|---|--:|--:|
| Sin montaje | 15 | 21,6 s |
| Con montaje | 11 | 1,5 s |

Los cuatro que faltan son pandas, numpy y sus dependencias.

### Qué no garantiza

Un cache mount puede estar vacío: porque es el primer build, porque BuildKit lo limpió o porque la máquina es otra. El `RUN` tiene que
funcionar igual, solo que más despacio. Si un paso **necesita** algo que dejó otro build, está roto y aún no lo sabes.

Por la misma razón, no pongas ahí el resultado. Esto deja una imagen sin binario:

```dockerfile
# antipatron: /out se desmonta al terminar el RUN
RUN --mount=type=cache,target=/out go build -o /out/app .
```

### Opciones

| Opción | Por defecto | Para qué |
|---|---|---|
| `target` | Obligatoria | Dónde se monta: la carpeta de caché del gestor |
| `id` | El valor de `target` | El nombre. Dos builds con el mismo `id` comparten carpeta |
| `sharing` | `shared` | Qué pasa si dos pasos la usan a la vez |
| `uid`, `gid`, `mode` | root, `0755` | Cuando el `RUN` no corre como root |

**`id`**: sin él, todos los proyectos que monten `/root/.cache/uv` comparten carpeta. Con uv es inofensivo y hasta útil, porque su
caché se organiza por contenido. Con herramientas menos cuidadosas, un proyecto estropea a otro. Un `id` propio lo evita y te deja
encontrarla después.

**`sharing`**: `shared` deja entrar a todos a la vez. Sirve si la herramienta sabe trabajar así, como uv, pnpm o Go. `apt` no: usa
`sharing=locked`, y el segundo espera al primero.

### Dónde está la caché de cada herramienta

| Herramienta | `target` | A tener en cuenta |
|---|---|---|
| uv | `/root/.cache/uv` | `UV_LINK_MODE=copy`: no puede enlazar entre sistemas de archivos |
| pnpm | La que indique `pnpm store path` | Depende de la versión y del usuario |
| Go, compilación | `/root/.cache/go-build` | Ahorra compilar, no descargar |
| Go, módulos | `/go/pkg/mod` | Descargas de dependencias |

Y retira la opción que apaga la caché: en la semana 02 usabas `uv sync --no-cache` para no engordar la capa. Con el montaje ya no
engorda, y con `--no-cache` uv no lo usaría.

### Caché externa

Exporta los pasos ya hechos para que otro builder los importe.

```bash
docker build --cache-to type=local,dest=/tmp/cache,mode=max -t app:1 .
docker build --cache-from type=local,src=/tmp/cache -t app:1 .
```

| Tipo | Dónde se guarda | Cuándo |
|---|---|---|
| `local` | Una carpeta | Aprender, o un servidor que conserva su disco |
| `registry` | Una etiqueta en un registro | Compartirla entre máquinas y personas |
| `inline` | Dentro de la propia imagen | Lo más simple; solo guarda la etapa final |
| `gha` | El almacén de GitHub Actions | Se estudia en la semana 13 |

### min y max

- **`mode=min`**, el valor por defecto: guarda las capas de la imagen final.
- **`mode=max`**: guarda también las de las etapas intermedias.

En un multi-stage la etapa cara es la de build, y `min` no guarda sus capas. En el proyecto de la práctica 01 ocupan 72 MB y 119 MB. Se
nota al cambiar el lock: con `max`, copiar uv y preparar la carpeta salen de la caché; con `min`, hay que descargar la imagen base y
repetirlos.

### Lo que la caché externa no lleva

Los cache mounts no se exportan. Un builder nuevo que importa la caché se salta el `RUN` si nada cambió, pero si el lock es otro
descarga todos los paquetes: su cache mount está vacío. Comprobado en el paso 7 de la práctica.

| Situación | Caché de capas | Cache mount | Caché externa |
|---|:--:|:--:|:--:|
| Mismo equipo, cambia el código | ✅ | | |
| Mismo equipo, cambia el lock | | ✅ | |
| Equipo nuevo, cambia el código | | | ✅ |
| Equipo nuevo, cambia el lock | | | En parte |

## 3. Cómo se usa

### Con apt

```dockerfile
RUN --mount=type=cache,id=mi-api-apt,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,id=mi-api-apt-lists,target=/var/lib/apt,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends file
```

Un `RUN` admite varios montajes. Para uno o dos paquetes del sistema no compensa: cambian una vez al año.

### Con un registro

```bash
docker build --push -t registro.example.com/api:1.4.0 \
  --cache-from type=registry,ref=registro.example.com/api:cache \
  --cache-to type=registry,ref=registro.example.com/api:cache,mode=max .
```

La etiqueta `:cache` no es una imagen que se pueda ejecutar: guarda capas para BuildKit. Va aparte de las versiones y se sobrescribe en
cada build. Si no existe todavía, el build avisa y sigue.

Quien pueda escribir en esa etiqueta puede decidir qué sale de tu build. Protégela como a la imagen.

### Medir

Mira lo que hace la herramienta, no solo el reloj:

```bash
docker build --progress=plain . 2>&1 | grep -E 'Prepared|Installed|CACHED'
```

**No midas con `--no-cache`**: repite los pasos y además les da cache mounts vacíos. Para forzar un `RUN` conservando el montaje, cambia
una de sus entradas.

```bash
docker buildx du --filter type=exec.cachemount --verbose | grep -E 'Size|Description'
```

Verificado con Docker 29.10.2, buildx 0.39.1 y uv 0.14.0, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Cache mount y `--no-cache` del gestor a la vez | Montas una carpeta que nadie usa | Quitar `--no-cache` de la instalación |
| Dejar el resultado en el montaje | Desaparece al acabar el `RUN` | Escribirlo en una ruta normal |
| Cache mount en lugar de ordenar bien | El `RUN` se repite con cada cambio de código | Primero el orden, después el montaje |
| `apt` con `sharing=shared` | Dos builds a la vez chocan por el bloqueo | `sharing=locked` |
| `--cache-to` sin `mode=max` en un multi-stage | No guarda la etapa que más tarda | `mode=max` |
| Medir con `--no-cache` | Concluyes que el montaje no sirve | Cambiar el lock |

## ✅ Checklist de Verificación

- [ ] Sé qué caché resuelve un lock nuevo y cuál una máquina nueva
- [ ] Sé por qué un cache mount no engorda la imagen
- [ ] Sé por qué mi `RUN` debe funcionar con el montaje vacío
- [ ] Sé qué pasa si dos proyectos usan el mismo `id`
- [ ] Sé qué guarda `mode=max` que `min` no
- [ ] Sé qué no viaja en la caché externa

---

| ← Anterior | Siguiente → |
|:---|---:|
| [BuildKit y buildx](01-buildkit-y-buildx.md) | [Secretos y SSH de build](03-secretos-y-ssh.md) |
