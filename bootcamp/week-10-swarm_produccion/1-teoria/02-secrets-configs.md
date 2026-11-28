# 🔐 Secrets y Configs del Clúster

<p align="center">
  <img src="../0-assets/02-secrets-configs.svg" alt="Secrets cifrados en Raft y montados solo en las tareas autorizadas" width="800">
</p>

## Secrets en Swarm

En la semana 07 los secrets de Compose eran archivos montados desde el host. En Swarm son **objetos del clúster**:

- Se guardan **cifrados** en el log Raft de los managers
- Viajan cifrados (TLS mutuo) solo a los nodos que ejecutan tareas autorizadas
- Se montan en **memoria** (`tmpfs`) en `/run/secrets/<nombre>`
- No aparecen en `docker inspect` ni en variables de entorno
- Tamaño máximo: 500 KB

```bash
printf 'S3cr3t-lab' | docker secret create db_password_v1 -    # Desde stdin
docker secret create tls_key ./certs/server.key                # Desde archivo
docker secret ls
docker secret inspect db_password_v1                           # Metadatos, nunca el valor
```

> 💡 Usa `printf` en lugar de `echo`: `echo` añade un salto de línea que acaba dentro de la contraseña.

### En un stack

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password    # Variante _FILE de la imagen
    secrets:
      - db_password

secrets:
  db_password:
    external: true              # Creado antes con docker secret create
    name: db_password_v1        # Nombre real en el clúster
```

Dentro del contenedor el archivo se llama como la clave del stack (`db_password`), no como el objeto (`db_password_v1`). Esa separación permite rotarlo.

---

## Configs

Las **configs** funcionan igual pero para datos no sensibles: `nginx.conf`, archivos de propiedades, certificados públicos.

```yaml
services:
  proxy:
    image: nginx:1.30-alpine
    configs:
      - source: nginx_conf
        target: /etc/nginx/conf.d/default.conf

configs:
  nginx_conf:
    file: ./nginx/default.conf     # El stack la crea desde el archivo local
    name: nginx_conf_v1
```

| Aspecto           | Secret                      | Config                    |
| ----------------- | --------------------------- | ------------------------- |
| Cifrado en Raft   | ✅                          | ❌                        |
| Montaje           | tmpfs en `/run/secrets/`    | Archivo en la ruta que elijas |
| Para              | Contraseñas, claves, tokens | Configuración             |

---

## Inmutables: Rotar con Versiones

Ni secrets ni configs se pueden modificar. Para cambiar uno se crea **otro** y se apunta el servicio al nuevo:

```bash
printf 'Nueva-clave' | docker secret create db_password_v2 -
```

```yaml
secrets:
  db_password:
    external: true
    name: db_password_v2          # Antes: db_password_v1
```

```bash
docker stack deploy -c stack.yml shop     # Solo se actualizan los servicios que lo usan
docker secret rm db_password_v1           # Cuando nada lo use
```

Sin stack, el equivalente es:

```bash
docker service update \
  --secret-rm db_password_v1 \
  --secret-add source=db_password_v2,target=db_password \
  shop_api
```

> ⚠️ Rotar el secret **no** cambia la contraseña dentro de PostgreSQL: `POSTGRES_PASSWORD_FILE` solo se usa al crear la base de datos. Primero cambia la contraseña en la BD (`ALTER USER`) y después rota el secret.

---

## ✅ Resumen

- Secrets cifrados en Raft y montados en memoria solo donde se usan
- Configs: lo mismo para configuración no sensible
- Son inmutables: rota con nombres versionados (`_v1`, `_v2`)
- La clave del stack define el nombre del archivo; `name:` el objeto real

---

## 📚 Referencias

- [Manage sensitive data with Docker secrets](https://docs.docker.com/engine/swarm/secrets/)
- [Store configuration data using Docker Configs](https://docs.docker.com/engine/swarm/configs/)

---

## 📚 Siguiente Tema

[→ 03. Rolling Updates y Rollback](./03-rolling-updates.md)
