# 🏆 Proyecto Semana 11 — Aplicación Production-Ready

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## 📋 Información del Proyecto

| Atributo     | Valor                                           |
| ------------ | ----------------------------------------------- |
| **Nombre**   | SecureShop — E-Commerce Docker Production-Ready |
| **Duración** | 1.5 horas                                       |
| **Nivel**    | Avanzado                                        |
| **Semana**   | 08 — Seguridad y Producción                     |

---

## 🎯 Descripción

SecureShop reúne todo lo aprendido hasta la semana 11. Construirás un stack e-commerce completo que aplique **todas** las buenas prácticas de seguridad y producción:

| Servicio | Imagen            | Seguridad                         |
| -------- | ----------------- | --------------------------------- |
| `nginx`  | nginx:1.30-alpine | No-root, read_only, cap_drop      |
| `api`    | Dockerfile        | No-root, healthcheck, secrets     |
| `db`     | postgres:16       | Secrets, healthcheck, sin puertos |
| `cache`  | valkey/valkey:9.2.2-alpine    | Healthcheck, sin puertos          |
| `worker` | Dockerfile        | No-root, sin puertos, escalable   |

---

## 📋 Requisitos de Seguridad (Obligatorios)

### Dockerfile (api y worker)

- [ ] Imagen base con **tag específico** (no `latest`)
- [ ] **Usuario no-root** creado con UID 1001
- [ ] `COPY --chown` para todos los archivos copiados
- [ ] `HEALTHCHECK` definido
- [ ] `.dockerignore` presente y completo
- [ ] Trivy scan sin vulnerabilidades **CRITICAL**

### docker-compose.yml

- [ ] `user: "1001:1001"` en todos los servicios con build
- [ ] `read_only: true` en api y worker
- [ ] `tmpfs: [/tmp]` donde se necesite escritura
- [ ] `cap_drop: [ALL]` en api, worker y nginx
- [ ] `security_opt: [no-new-privileges:true]` en todos
- [ ] `secrets:` para db_password y jwt_secret (NO en `environment:`)
- [ ] healthchecks con `condition: service_healthy`
- [ ] Redes separadas: `public-net` e `internal-net`
- [ ] `restart: unless-stopped` en todos
- [ ] `logging` con `max-size` y `max-file`
- [ ] `deploy.resources.limits` en api y worker

### CI/CD

- [ ] `.github/workflows/docker.yml` con build → test → scan
- [ ] `exit-code: 1` en Trivy para bloquear si hay CRITICAL

---

## 🗂️ Estructura Esperada

```
secureshop/
├── .github/
│   └── workflows/
│       └── docker.yml
├── docker-compose.yml
├── docker-compose.override.yml    # Desarrollo
├── .env
├── .env.example
├── .gitignore
├── secrets/
│   ├── README.md
│   ├── db_password.txt            # .gitignore
│   └── jwt_secret.txt             # .gitignore
├── nginx/
│   ├── nginx.conf
│   └── html/
│       └── index.html
├── api/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   ├── main.py
│   └── tests/
│       └── test_api.py
└── worker/
    ├── Dockerfile
    ├── requirements.txt
    └── worker.py
```

---

## 📦 Starter Code

### `starter/api/Dockerfile` (con TODOs)

```dockerfile
# TODO: Usar tag específico de python:3.12-slim
FROM python:3.12-slim

# TODO: Crear grupo y usuario no-root (uid/gid 1001)

# TODO: Instalar dependencias como root
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# TODO: Copiar código con --chown correcto

# TODO: Cambiar al usuario no-root (USER)

EXPOSE 8000

# TODO: Agregar HEALTHCHECK

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### `starter/docker-compose.yml` (con TODOs)

```yaml
x-base: &base
  restart: unless-stopped
  logging:
    driver: json-file
    options:
      max-size: "10m"
      max-file: "3"
  # TODO: Agregar security_opt no-new-privileges

services:
  nginx:
    <<: *base
    image: nginx:1.30-alpine
    ports:
      - "80:80"
    # TODO: cap_drop, read_only, tmpfs, user

  api:
    <<: *base
    build: ./api
    # TODO: user, read_only, tmpfs, cap_drop, security_opt
    # TODO: secrets con los nombres correctos
    # TODO: depends_on con condition: service_healthy
    # TODO: healthcheck
    # TODO: deploy.resources.limits
    networks:
      - public-net
      - internal-net

  worker:
    <<: *base
    build: ./worker
    # TODO: mismo hardening que api
    # TODO: sin puertos (para poder escalar)
    networks:
      - internal-net

  db:
    <<: *base
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${DB_NAME:-shopdb}
      POSTGRES_USER: ${DB_USER:-shopuser}
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    # TODO: secrets
    # TODO: healthcheck pg_isready
    # TODO: volumes para persistencia
    networks:
      - internal-net

  cache:
    <<: *base
    image: valkey/valkey:9.2.2-alpine
    # TODO: healthcheck valkey-cli ping
    networks:
      - internal-net

secrets:
  # TODO: Definir db_password y jwt_secret

volumes:
  # TODO: Definir volúmenes necesarios

networks:
  public-net:
  internal-net:
    internal: true
```

---

## 🏁 Criterios de Aceptación

1. `docker compose up -d --build` sin errores
2. `docker compose ps` → todos `Up (healthy)`
3. `docker compose exec api id` → NO muestra root
4. `docker compose exec api touch /evil` → Read-only file system (error)
5. `trivy image secureshop-api:1.0 --severity CRITICAL` → 0 CVEs O < 3
6. `docker compose exec nginx ping db` → falla (aislamiento de redes)
7. `docker compose exec api env | grep -i pass` → NO muestra contraseñas
8. `docker compose up -d --scale worker=3` funciona

---

## 📊 Rúbrica del Proyecto

| Criterio                        | Puntos  |
| ------------------------------- | ------- |
| Dockerfile no-root + hardening  | 20      |
| Compose con secrets y seguridad | 25      |
| Healthchecks + depends_on       | 15      |
| Scan Trivy sin CRITICALs        | 20      |
| Pipeline CI/CD funcional        | 20      |
| **Total**                       | **100** |

---

## 🎓 ¡Felicidades!

Al completar este proyecto habrás dominado:

- ✅ Fundamentos de contenedores y Docker Engine
- ✅ Construcción y optimización de imágenes
- ✅ Redes y volúmenes
- ✅ Orquestación con Docker Compose
- ✅ Seguridad, secrets y CI/CD

**Siguiente paso**: en la [Semana 15 →](../../week-15-docker_swarm/README.md) montarás un clúster Docker Swarm, y en la semana 16 desplegarás este mismo SecureShop en él. Guarda tu proyecto.

---

_"Un contenedor sin seguridad es solo un proceso con alias bonito." — Bootcamp Docker_
