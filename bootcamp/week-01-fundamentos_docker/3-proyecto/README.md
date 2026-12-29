# Proyecto — Entorno de desarrollo multiservicio

> Un comando levanta web, base de datos, caché y administrador; otro lo borra todo sin dejar rastro. Los dos los
> escribes tú, y sabes explicar cada línea.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 🎯 Objetivo

Escribir dos scripts, `up.sh` y `down.sh`, que crean y destruyen un entorno de cuatro servicios con `docker run`.
**Tiempo estimado**: 2,5 h.

Hacerlo a mano tiene un propósito. En la semana 07, Docker Compose hará lo mismo con un archivo, y lo entenderás
porque ya habrás resuelto tú cada problema: el orden, la espera, los nombres y la limpieza.

## 📦 Qué construyes

![Tu navegador llega a nginx por el 8080 y a Adminer por el 8081; PostgreSQL y Valkey solo se alcanzan desde la red s01-net](../0-assets/05-entorno-multiservicio.svg)

| Contenedor | Imagen | Puerto en tu equipo | Para qué |
|---|---|---|---|
| `s01-web` | `nginx:1.30.9-alpine` | `127.0.0.1:8080` → 80 | La portada de tu dominio |
| `s01-db` | `postgres:18.7-alpine` | Ninguno | Los datos |
| `s01-cache` | `valkey/valkey:9.2.2-alpine` | Ninguno | La caché |
| `s01-admin` | `adminer:5.4.2` | `127.0.0.1:8081` → 8080 | Ver la base desde el navegador |

El punto de partida está en `starter/`, con once `TODO` numerados:

```
starter/
├── up.sh              TODO 1 a 7
├── down.sh            TODO 8 y 9
├── web/index.html     TODO 10
└── db/schema.sql      TODO 11
```

### Lo que necesitas saber de redes

Las redes tienen su semana, la 05. Para este proyecto bastan tres ideas:

- `docker network create s01-net` crea una red propia, y `--network s01-net` conecta un contenedor a ella.
- En una red propia, **el nombre del contenedor funciona como dirección**: Adminer llega a la base con el servidor
  `s01-db`. En la red que Docker usa por defecto, eso no funciona.
- Entre contenedores de la misma red no hace falta publicar puertos. `-p` solo sirve para entrar desde tu equipo.

### La espera

`docker run -d` vuelve en cuanto el proceso arranca, pero PostgreSQL tarda unos segundos en estar listo. Además, la
primera vez arranca un servidor temporal para preparar los datos, lo apaga y arranca el definitivo. El temporal solo
atiende por un socket interno, así que pregunta por red para no confundirlos:

```bash
docker exec s01-db pg_isready -h 127.0.0.1
# 127.0.0.1:5432 - accepting connections
```

Tu script repite esa pregunta hasta que `pg_isready` devuelva un código 0, y se rinde a los 30 intentos.

## ✅ Requisitos verificables

Ejecuta cada comando desde tu carpeta de entrega, con el entorno levantado.

**1. Un solo comando levanta todo**, y se puede repetir:

```bash
./up.sh && ./up.sh > /dev/null; echo "código $?"
# ...
# código 0
docker ps --filter name=s01- --format '{{.Names}} | {{.Image}}' | sort
# s01-admin | adminer:5.4.2
# s01-cache | valkey/valkey:9.2.2-alpine
# s01-db | postgres:18.7-alpine
# s01-web | nginx:1.30.9-alpine
```

**2. La web y Adminer responden, solo en tu equipo**:

```bash
docker port s01-web; docker port s01-admin
# 80/tcp -> 127.0.0.1:8080
# 8080/tcp -> 127.0.0.1:8081
curl -s http://127.0.0.1:8080/ | grep '<h1>'
#     <h1>Biblioteca de barrio</h1>
```

**3. La base y la caché no publican nada**:

```bash
docker port s01-db; docker port s01-cache
# (sin salida)
docker exec s01-cache valkey-cli ping
# PONG
```

**4. Los servicios se encuentran por su nombre**:

```bash
docker exec s01-web nc -zv -w 2 s01-db 5432
# s01-db (192.168.192.2:5432) open
```

**5. La base tiene tu tabla, con todas sus columnas comentadas**. Cambia `dev`, `biblioteca` y `books` por los tuyos:

```bash
docker exec s01-db psql -U dev -d biblioteca -c 'SELECT * FROM books'
#  id |    title     | stock
# ----+--------------+-------
#   1 | Pedro Páramo |     3
#   2 | La vorágine  |     2
docker exec s01-db psql -U dev -d biblioteca -tAc "SELECT count(*) FROM pg_attribute WHERE attrelid = 'books'::regclass AND attnum > 0 AND col_description(attrelid, attnum) IS NULL"
# 0
```

**6. Los cuatro tienen límite de memoria**. Ningún `0` en la segunda columna:

```bash
docker inspect s01-web s01-db s01-cache s01-admin --format '{{.Name}} {{.HostConfig.Memory}}'
# /s01-web 67108864
# /s01-db 268435456
# /s01-cache 67108864
# /s01-admin 134217728
```

**7. `down.sh` borra lo tuyo y nada más**, y se puede ejecutar dos veces:

```bash
./down.sh > /dev/null && ./down.sh; echo "código $?"
# código 0
docker ps -aq --filter name=s01- | wc -l
# 0
docker network ls -q --filter name=s01-net | wc -l
# 0
```

**8. Entras en Adminer** desde `http://127.0.0.1:8081` con el sistema **PostgreSQL**, el servidor `s01-db` y tu usuario, y
ves tu tabla.

## 🎨 Criterios de calidad

- Cada `docker run` lleva un comentario que dice **por qué** está ahí, no lo que ya se lee en el comando
- Todas las imágenes con su versión exacta
- Los límites de memoria salen de mirar `docker stats` con el entorno en marcha, y lo cuentas en tu README
- Si la base no arranca, `up.sh` termina con código 1 y enseña sus logs
- `down.sh` nombra lo que borra; no usa `prune` ni listas de todos los contenedores

La contraseña de laboratorio es `cambiame` y se queda en `up.sh` solo porque este entorno vive en tu equipo y sus datos son
inventados. En la semana 08 aprenderás a sacarla de ahí.

## 💡 Adaptación a tu dominio

El dominio te lo asigna el instructor. Adapta tres cosas: el nombre de la base, la tabla de `db/schema.sql` con al menos
dos registros inventados, y la portada. Los nombres `s01-` de los contenedores no cambian.

Ejemplo con una biblioteca de barrio: la base se llama `biblioteca` y la tabla `books` guarda el título y los ejemplares
disponibles.

## 🚦 Cómo entregarlo

Un repositorio con esta estructura:

```
├── README.md          cómo se usa y las respuestas de abajo
├── USO-IA.md
├── up.sh
├── down.sh
├── web/index.html
├── db/schema.sql
└── diagnostico.md     el de la práctica 05
```

En el README respondes, con tus palabras:

1. ¿Por qué la base no publica puerto y Adminer sí llega a ella?
2. ¿Qué pasaría si quitas la espera del `TODO 6`? Pruébalo y pega el error.
3. ¿Qué datos se pierden al ejecutar `down.sh` y por qué?

En la sustentación ejecutas los scripts, el instructor provoca un fallo y tú lo diagnosticas.

## 🧯 Errores comunes

| Síntoma | Causa | Solución |
|---|---|---|
| `permission denied: ./up.sh` | El script no tiene permiso de ejecución | `chmod +x up.sh down.sh` |
| `network with name s01-net already exists` | `down.sh` no borra la red | Completa el `TODO 9` |
| Al borrar la red: `has active endpoints` | Queda algún contenedor conectado | Borra primero los contenedores y después la red |
| Adminer: `could not translate host name` | Un contenedor quedó fuera de `s01-net`, o el servidor está mal escrito | Revisa `--network` y escribe `s01-db` |
| `connection to server on socket ... failed` al cargar el esquema | No esperaste, o preguntaste por el socket | `pg_isready` con `-h 127.0.0.1` |
| `psql` termina sin crear nada | Falta `-i` en `docker exec` y el archivo no llega | `docker exec -i` |
| nginx responde 403 en la portada | `index.html` no se puede leer dentro del contenedor | `chmod 644 web/index.html` y vuelve a levantar |

## 🔗 Navegación

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 05 — Diagnosticar contenedores](../2-practicas/05-diagnosticar-contenedores.md) | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
