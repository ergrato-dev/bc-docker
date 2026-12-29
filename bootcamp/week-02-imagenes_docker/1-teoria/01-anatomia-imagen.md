# Anatomía de una imagen

> Una imagen no es un archivo enorme, sino una lista de piezas pequeñas identificadas por su hash. Entender esas piezas
> explica por qué una descarga dice «Already exists», por qué borrar no adelgaza y por qué cien contenedores comparten disco.

![Dos contenedores comparten las mismas capas de solo lectura y cada uno tiene su propia capa de escritura](../0-assets/01-capas-y-escritura.svg)

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Nombrar las cuatro piezas de una imagen: índice, manifiesto, configuración y capas
- Explicar qué guarda una capa y qué no
- Predecir qué pasa en el disco cuando un contenedor lee, modifica o borra un archivo de su imagen
- Demostrar que un archivo borrado en una capa posterior sigue dentro de la imagen
- Distinguir el tamaño que se descarga del que se ocupa

## 1. Qué problema resuelve

Tienes diez servicios de Node en un servidor. Cada uno necesita Alpine y Node, unos 180 MB sin comprimir. Si cada imagen fuera
un archivo cerrado, ocuparías diez veces lo mismo, y cada despliegue volvería a descargarlo todo para cambiar unas líneas
de código.

La solución es partir la imagen en **capas**. Lo común se guarda una vez y se comparte. Al publicar una versión nueva
viajan solo las capas que cambiaron, que suelen ser unos kilobytes.

En la [semana 01](../../week-01-fundamentos_docker/2-practicas/02-explorar-imagenes.md) viste las capas desde fuera, con
`docker history`. Aquí ves de qué están hechas.

## 2. Cómo funciona

### Las cuatro piezas

![Un índice apunta a un manifiesto por plataforma; el manifiesto, a una configuración y a una lista de capas](../0-assets/02-indice-manifiesto-capas.svg)

| Pieza | Qué contiene | Formato |
|---|---|---|
| **Índice** | Un manifiesto por plataforma: `linux/amd64`, `linux/arm64`… | JSON |
| **Manifiesto** | El digest de la configuración y el de cada capa, en orden | JSON |
| **Configuración** | Cómo arrancar (`Cmd`, `Entrypoint`, `Env`, `User`, `WorkingDir`) y el historial | JSON |
| **Capa** | Un conjunto de archivos añadidos, cambiados o borrados | tar, normalmente comprimido con gzip |

Cada pieza se guarda con el `sha256` de su contenido como nombre. Las de arriba apuntan a las de abajo por ese hash. Si cambia
un byte de una capa, cambian el digest de la capa, el del manifiesto y el del índice. Por eso un digest identifica la imagen
completa.

Este es un manifiesto real, recortado:

```json
{
  "mediaType": "application/vnd.oci.image.manifest.v1+json",
  "config": {
    "mediaType": "application/vnd.oci.image.config.v1+json",
    "digest": "sha256:40490654d096…",
    "size": 8240
  },
  "layers": [
    { "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip", "digest": "sha256:da0a1c98e295…", "size": 3873817 },
    { "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip", "digest": "sha256:bb13f0333d2b…", "size": 57669609 }
  ]
}
```

La primera capa, de 3,9 MB, es Alpine. La segunda, de 57,7 MB, es Node. Dentro no hay etiquetas: una etiqueta es una nota
externa que dice «`app:1.0` es este digest».

### Qué instrucciones crean capas

| Instrucción | ¿Capa con archivos? | Qué cambia |
|---|:--:|---|
| `RUN`, `COPY`, `ADD` | Sí | El sistema de archivos |
| `WORKDIR` | Sí, mínima | Crea la carpeta y la anota en la configuración |
| `ENV`, `CMD`, `ENTRYPOINT`, `EXPOSE`, `USER`, `LABEL`, `HEALTHCHECK` | No | Solo la configuración |

Las filas de `0B` en `docker history` son las del último grupo.

### Una capa guarda diferencias

Una capa no contiene el sistema completo, sino lo que cambió respecto a la anterior. El driver de almacenamiento apila todas y
tu proceso ve una sola carpeta raíz. Si un archivo está en varias capas, gana el de la más alta.

¿Y cómo se anota un borrado, si las capas de abajo no se pueden tocar? Con un archivo marcador, un **whiteout**: borrar
`app/.env` crea `app/.wh..env` en la capa nueva. El marcador tapa el original, que **sigue en su capa** y viaja con la imagen.

Dos consecuencias que comprobarás en la [práctica 03](../2-practicas/03-contexto-y-dockerignore.md):

- Borrar en una instrucción posterior no reduce el tamaño.
- Un secreto copiado y borrado después sigue ahí para quien descargue la imagen.

### Copy-on-write

Al crear un contenedor, Docker no copia la imagen: añade encima una capa de escritura vacía. A partir de ahí:

| El contenedor… | Qué ocurre |
|---|---|
| Lee un archivo de la imagen | Lo lee de su capa. No se copia nada |
| Modifica un archivo de la imagen | Se copia entero a la capa de escritura y se cambia la copia |
| Crea un archivo | Va directo a la capa de escritura |
| Borra un archivo de la imagen | Se crea un marcador en la capa de escritura; el original no cambia |

Esto es **copy-on-write**: se copia solo cuando se escribe. Cambiar un byte de un archivo de 2 GB copia los 2 GB. Es una de las
razones para guardar las bases de datos en un volumen, que verás en la semana 06.

### Dos tamaños para la misma imagen

- **CONTENT SIZE**: las capas comprimidas. Es lo que viaja por la red.
- **DISK USAGE**: lo que ocupa en tu equipo. El almacén de containerd suma la forma comprimida y la descomprimida.

`docker image ls` cuenta cada imagen entera, aunque comparta capas. Diez imágenes de 244 MB sobre la misma base no suman
2,4 GB. `docker system df -v` separa lo compartido de lo propio.

## 3. Cómo se usa

### Ver las capas y la configuración

```bash
docker image inspect node:24.24.0-alpine --format '{{len .RootFS.Layers}} capas'
# 4 capas
docker image inspect node:24.24.0-alpine --format '{{json .Config.Entrypoint}} {{json .Config.Cmd}}'
# ["docker-entrypoint.sh"] ["node"]
```

### Ver qué cambió un contenedor

`docker diff` lee la capa de escritura. `A` es añadido, `C` cambiado y `D` borrado:

```bash
docker diff s02-hola
# C /tmp
# A /tmp/a
# C /app
# C /app/server.js
# C /etc
# D /etc/motd
```

Las carpetas aparecen como `C` porque cambió su contenido.

### Abrir una imagen por dentro

`docker save` exporta la imagen. Es un tar con un índice y una carpeta de piezas nombradas por su hash:

```bash
mkdir /tmp/s02-imagen
docker save s02-hola:2 | tar -x -C /tmp/s02-imagen
ls /tmp/s02-imagen
# blobs  index.json  manifest.json  oci-layout
rm -r /tmp/s02-imagen
```

Todo lo que hay en `blobs/sha256/` es legible: JSON o un tar comprimido. Una imagen **no está cifrada**, y quien la descarga
puede leer cada capa.

### Comprobar que borrar no adelgaza

```dockerfile
FROM alpine:3.25.1
RUN dd if=/dev/urandom of=/big bs=1M count=50
RUN rm /big
```

Comparado con las mismas dos órdenes en un solo `RUN`, unidas por `&&`:

| | DISK USAGE | CONTENT SIZE |
|---|--:|--:|
| Dos `RUN` | 118 MB | 56,3 MB |
| Un `RUN` | 13 MB | 3,88 MB |

Con un solo `RUN`, la capa se cierra cuando `/big` ya no existe.

Verificado con Docker 29.10.2 y el almacén de containerd, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Borrar en un `RUN` lo que creó otro | El original sigue en su capa y el tamaño no baja | Crear y borrar en el mismo `RUN`, o multi-stage |
| Copiar un secreto y borrarlo después | Cualquiera lo extrae con `docker save` | Que no entre: `.dockerignore` |
| Unir todo el Dockerfile en un solo `RUN` para «ahorrar capas» | Pierdes la caché: cualquier cambio lo repite todo | Agrupa solo lo que crea y borra temporales |
| Corregir un contenedor en marcha y seguir con él | El cambio se pierde al recrearlo | Cambia el Dockerfile y reconstruye |
| ❌ `docker commit` para fabricar imágenes | Nadie sabe cómo se hizo ni puede repetirlo | Un Dockerfile en el repositorio |

## ✅ Checklist de Verificación

- [ ] Sé decir qué guarda el manifiesto y qué guarda la configuración
- [ ] Sé por qué el digest del índice identifica todas las capas
- [ ] Sé qué instrucciones crean capas con archivos
- [ ] Sé qué es un whiteout y por qué un archivo borrado sigue en la imagen
- [ ] Sé qué se copia cuando un contenedor modifica un archivo grande
- [ ] Sé qué diferencia hay entre CONTENT SIZE y DISK USAGE

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Semana 02](../README.md) | [Dockerfile básico](02-dockerfile-basico.md) |
