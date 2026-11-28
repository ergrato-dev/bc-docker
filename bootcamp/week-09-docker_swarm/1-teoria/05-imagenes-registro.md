# 📦 Imágenes y Registro en el Clúster

<p align="center">
  <img src="../0-assets/05-imagenes-registro.svg" alt="Build en un nodo, push al registro y pull desde todos los nodos" width="800">
</p>

## El Error Más Común al Empezar

En Compose, `docker compose up --build` construye la imagen y la usa en el mismo host. En Swarm eso **no funciona**:

```bash
docker build -t miapp:1.0 .          # La imagen existe SOLO en este nodo
docker service create --name app --replicas 3 miapp:1.0
# image miapp:1.0 could not be accessed on a registry to record its digest. ...
docker service ps app --no-trunc
# app.1  manager1  Running
# app.2  worker1   Rejected  "pull access denied for miapp, repository does not exist ..."
# app.3  worker2   Rejected  "pull access denied for miapp, repository does not exist ..."
```

Cada nodo descarga la imagen **por su cuenta**. Si la imagen no está en un registro que todos los nodos alcancen, solo arranca la réplica que cae en el nodo donde se construyó.

> 💡 Regla de oro: en Swarm, **toda imagen vive en un registro**. Se construye en CI (semana 08), se sube y el clúster la descarga.

---

## Flujo Build → Push → Deploy

```bash
# 1. Construir con el nombre completo del registro
docker build -t registry.ejemplo.edu.co/sigc/api:1.4.2 .

# 2. Subir
docker push registry.ejemplo.edu.co/sigc/api:1.4.2

# 3. Desplegar: cada nodo hace pull
docker service create --name api --replicas 3 registry.ejemplo.edu.co/sigc/api:1.4.2
```

| Opción de registro         | Cuándo                                                 |
| -------------------------- | ------------------------------------------------------ |
| Docker Hub / GHCR          | Imágenes públicas o con cuenta de organización        |
| GitLab / GitHub Container Registry privado | El código ya vive allí; integra con CI |
| `registry` propio (on-premise) | Red interna sin salida a internet, o control total |
| Harbor                     | Registro on-premise con escaneo, roles y réplica       |

---

## Registros Privados: --with-registry-auth

```bash
docker login registry.ejemplo.edu.co
docker service create --with-registry-auth --name api registry.ejemplo.edu.co/sigc/api:1.4.2
```

`--with-registry-auth` envía tus credenciales (cifradas) a los nodos que ejecuten tareas del servicio. Sin esa opción los workers reciben `unauthorized` al descargar.

También vale para `docker service update` y `docker stack deploy`.

---

## Etiquetas y Digests

Al crear o actualizar un servicio, el manager **resuelve la etiqueta a un digest** (`sha256:…`) y todos los nodos usan exactamente esa imagen:

```bash
docker service inspect api --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}'
# registry.ejemplo.edu.co/sigc/api:1.4.2@sha256:a901cbe4…
```

Así, aunque alguien vuelva a subir `1.4.2` con otro contenido, el clúster no mezcla versiones.

| Práctica                              | Motivo                                           |
| ------------------------------------- | ------------------------------------------------ |
| ✅ Etiqueta por versión (`1.4.2`, sha de git) | Saber qué corre y poder volver atrás       |
| ❌ `latest`                           | No sabes qué versión corre en cada nodo          |
| ✅ Reconstruir y **subir otra etiqueta** para cada cambio | `service update` detecta el cambio |

---

## Registro de Laboratorio

En los ejercicios el laboratorio incluye un servicio `registry` accesible como `registry:5000`. Los nodos DinD arrancan con `--insecure-registry=registry:5000` porque ese registro **no tiene TLS**.

```bash
# Dentro de manager1
docker build -t registry:5000/hello:1.0 /workspace/hello
docker push registry:5000/hello:1.0
```

> ⚠️ `--insecure-registry` es **solo para laboratorio**. En producción el registro va con TLS y autenticación.

---

## ✅ Resumen

- Swarm no construye: cada nodo hace `pull` desde un registro
- Usa etiquetas de versión, nunca `latest`
- Swarm fija la imagen por digest para que todos los nodos corran lo mismo
- Registro privado → `--with-registry-auth`

---

## 📚 Referencias

- [Deploy a registry server](https://distribution.github.io/distribution/about/deploying/)
- [docker service create --with-registry-auth](https://docs.docker.com/reference/cli/docker/service/create/)

---

## 📚 Siguiente Paso

[→ Ejercicio 01: Laboratorio de Clúster](../2-ejercicios/01-laboratorio-cluster/README.md)
