# 🏆 Proyecto Final — SecureShop en Swarm

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 📋 Información del Proyecto

| Atributo     | Valor                                         |
| ------------ | --------------------------------------------- |
| **Nombre**   | SecureShop en Swarm — Stack de producción     |
| **Duración** | 1.5 horas (+ trabajo autónomo)                |
| **Nivel**    | Avanzado                                      |
| **Semana**   | 10 — Proyecto Final del Bootcamp              |

---

## 🎯 Descripción

En la semana 08 construiste SecureShop para un solo host. Ahora lo llevas a un **clúster de 3 nodos** como se haría en producción: imágenes en un registro, secrets del clúster, redes separadas, base de datos fijada a su nodo, actualizaciones sin corte con rollback automático y un runbook para quien opere el sistema.

| Servicio | Imagen                                  | Réplicas | Redes          | Claves                                   |
| -------- | --------------------------------------- | -------- | -------------- | ---------------------------------------- |
| `proxy`  | `nginx:1.30-alpine`                     | 2        | front          | Único servicio con puerto publicado; config |
| `api`    | `registry:5000/secureshop-api:<versión>` | 3        | front, back    | Secret, healthcheck, `start-first`, spread |
| `worker` | La misma imagen de `api`                | 2        | back           | Healthcheck desactivado                  |
| `db`     | `postgres:16-alpine`                    | 1        | back           | Secret, volumen, constraint `db=true`    |
| `cache`  | `redis:7-alpine`                        | 1        | back           | Healthcheck                              |

> 📌 Puedes usar las imágenes de tu SecureShop de la semana 08 o la API de referencia de abajo. El dominio de la tienda lo asigna el instructor.

---

## 📋 Requisitos

### Stack (`stack.yml`)

- [ ] Ninguna opción ignorada por Swarm (`build`, `restart`, `container_name`, `depends_on`)
- [ ] Red `back` con `internal: true`; solo `proxy` publica puertos
- [ ] `db_password` como secret externo **versionado** (`db_password_v1`); nada sensible en `environment`
- [ ] Configuración de Nginx como `config` del clúster
- [ ] `update_config` con `start-first`, `failure_action: rollback` y `monitor`, más `rollback_config`
- [ ] Healthchecks en `api`, `db` y `cache`; desactivado en `worker`
- [ ] `db` con constraint `node.labels.db == true`
- [ ] `api` con `spread: node.labels.zona`
- [ ] `limits` en todos los servicios; `reservations` en `api`

### Scripts

- [ ] `build.sh VERSION`: construye y publica `secureshop-api:VERSION`
- [ ] `deploy.sh`: labels de nodos, secret si no existe y `docker stack deploy`

### Operación demostrada (evidencias en el README)

- [ ] Actualización 1.0 → 1.1 con bucle de `curl` en `err=0`
- [ ] Versión 1.2 defectuosa revertida sola (`rollback_completed`)
- [ ] Rotación `db_password_v1` → `db_password_v2`
- [ ] `drain` de worker1 sin errores en el bucle de `curl`

### Runbook (`RUNBOOK.md`)

- [ ] Despliegue desde cero
- [ ] Actualizar versión y qué hacer si hay rollback
- [ ] Rotar un secret (incluido el aviso sobre la contraseña real de PostgreSQL)
- [ ] Mantenimiento de un nodo y qué pasa si es el de la BD
- [ ] Backup y restauración del estado del clúster y del volumen de la BD

---

## 🗂️ Estructura Esperada

```
secureshop-swarm/
├── README.md                  # Evidencias
├── RUNBOOK.md                 # Procedimientos de operación
├── stack.yml
├── build.sh
├── deploy.sh
├── nginx/
│   └── default.conf
└── api/
    ├── Dockerfile
    ├── .dockerignore
    ├── app.py
    └── worker.py
```

---

## 📦 Starter Code

### API de referencia (`api/app.py`)

Responde con versión, contenedor y nodo, y su `/health` comprueba que llega a `db`, a `cache` y que el secret existe:

```python
"""API mínima de SecureShop para Swarm (solo biblioteca estándar)."""
import os
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = os.getenv("APP_VERSION", "1.0")
NODE = os.getenv("NODE_NAME", "desconocido")
SECRET_FILE = os.getenv("DB_PASSWORD_FILE", "/run/secrets/db_password")


def alcanzable(host, puerto):
    """True si hay conexión TCP con host:puerto."""
    try:
        with socket.create_connection((host, puerto), timeout=1):
            return True
    except OSError:
        return False


def estado():
    return {
        "db": alcanzable(os.getenv("DB_HOST", "db"), 5432),
        "cache": alcanzable(os.getenv("CACHE_HOST", "cache"), 6379),
        "secret": os.path.isfile(SECRET_FILE),
    }


class Handler(BaseHTTPRequestHandler):
    def responder(self, codigo, texto):
        self.send_response(codigo)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(texto.encode())

    def do_GET(self):
        if self.path == "/health":
            ok = all(estado().values())
            self.responder(200 if ok else 503, "ok\n" if ok else "degradado\n")
            return
        e = estado()
        self.responder(
            200,
            f"secureshop-api version={VERSION} contenedor={socket.gethostname()} "
            f"nodo={NODE} db={e['db']} cache={e['cache']} secret={e['secret']}\n",
        )

    def log_message(self, *args):
        pass


HTTPServer(("", 8080), Handler).serve_forever()
```

### `api/worker.py`

```python
"""Worker de SecureShop: comprueba la caché cada 5 segundos."""
import os
import socket
import time

NODE = os.getenv("NODE_NAME", "desconocido")

while True:
    try:
        with socket.create_connection((os.getenv("CACHE_HOST", "cache"), 6379), timeout=1) as s:
            s.sendall(b"PING\r\n")
            print(f"[{NODE}] cache: {s.recv(16).decode().strip()}", flush=True)
    except OSError as error:
        print(f"[{NODE}] cache no disponible: {error}", flush=True)
    time.sleep(5)
```

### `api/Dockerfile`

```dockerfile
FROM python:3.12-slim

RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --shell /bin/false --no-create-home appuser

WORKDIR /app
COPY --chown=appuser:appgroup app.py worker.py ./
USER appuser

ARG APP_VERSION=1.0
ENV APP_VERSION=$APP_VERSION

EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"]

CMD ["python", "app.py"]
```

```bash
# Construir una versión concreta
docker build --build-arg APP_VERSION=1.1 -t registry:5000/secureshop-api:1.1 api
```

### `nginx/default.conf`

```nginx
server {
    listen 80;

    location / {
        proxy_pass http://api:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### `stack.yml` (con TODOs)

```yaml
# SecureShop en Swarm — docker stack deploy -c stack.yml shop

# TODO: ancla x-update con update_config (parallelism 1, delay 5s, start-first,
#       failure_action rollback, monitor 20s) y rollback_config (start-first)

services:
  proxy:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"
    # TODO: config nginx_conf montada en /etc/nginx/conf.d/default.conf
    networks:
      - front
    deploy:
      replicas: 2
      # TODO: update_config/rollback_config (ancla) y limits

  api:
    image: registry:5000/secureshop-api:${API_VERSION:-1.0}
    environment:
      NODE_NAME: "{{.Node.Hostname}}"
      # TODO: ruta del secret (DB_PASSWORD_FILE)
    # TODO: secret db_password
    networks:
      - front
      - back
    deploy:
      replicas: 3
      # TODO: update_config/rollback_config (ancla)
      # TODO: preferencia spread por node.labels.zona
      # TODO: limits y reservations

  worker:
    image: registry:5000/secureshop-api:${API_VERSION:-1.0}
    command: ["python", "worker.py"]
    # TODO: ¿qué pasa con el HEALTHCHECK de la imagen?
    networks:
      - back
    deploy:
      replicas: 2

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: shopdb
      POSTGRES_USER: shopuser
      # TODO: contraseña desde el secret (variante _FILE)
    # TODO: secret, volumen db-data, healthcheck pg_isready
    networks:
      - back
    deploy:
      replicas: 1
      # TODO: constraint node.labels.db == true y limits

  cache:
    image: redis:7-alpine
    # TODO: healthcheck redis-cli ping
    networks:
      - back

networks:
  front:
    driver: overlay
  back:
    driver: overlay
    # TODO: sin salida a internet

volumes:
  db-data:

configs:
  # TODO: nginx_conf desde ./nginx/default.conf con nombre versionado

secrets:
  # TODO: db_password externo con nombre versionado (db_password_v1)
```

---

## 🏁 Criterios de Aceptación

1. `docker stack services shop` → todas las réplicas `N/N`
2. `curl localhost:8080` → `db=True cache=True secret=True`
3. `docker service inspect shop_api --format '{{.Spec.TaskTemplate.ContainerSpec.Env}}'` → sin contraseñas
4. Desde `db`: `wget -qO- -T 3 https://example.com` falla (red `back` interna, sin salida)
5. `docker service ps shop_db` → siempre en el nodo con `db=true`
6. `API_VERSION=1.1 docker stack deploy …` con `err=0` en el bucle de `curl`
7. `API_VERSION=1.2 …` (rota) → `rollback_completed`
8. `docker exec <api> cat /run/secrets/db_password` muestra el valor de `db_password_v2` tras rotar

---

## 📊 Evaluación

Ver criterios de Producto y requisitos de certificación en la [rúbrica de la semana](../rubrica-evaluacion.md).

---

## 🎓 ¡Felicidades!

Al completar este proyecto habrás dominado:

- ✅ Fundamentos de contenedores y Docker Engine
- ✅ Construcción y optimización de imágenes
- ✅ Redes y volúmenes
- ✅ Docker Compose
- ✅ Seguridad, secrets y CI/CD
- ✅ Orquestación de un clúster con Docker Swarm

**Siguiente paso**: [Bootcamp Kubernetes →](https://github.com/ergrato-dev/bc-kubernetes), cuando la escala o el ecosistema lo pidan.

---

_"Un servicio no está en producción hasta que sabes actualizarlo, revertirlo y restaurarlo." — Bootcamp Docker_
