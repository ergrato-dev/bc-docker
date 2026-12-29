# 💻 Ejercicio 03: Imagen Propia, Overlay y Routing Mesh

## 📋 Información del Ejercicio

| Atributo          | Valor                                                     |
| ----------------- | --------------------------------------------------------- |
| **Duración**      | 55 minutos                                                |
| **Nivel**         | Intermedio                                                |
| **Objetivos**     | Distribuir una imagen propia y conectar servicios entre nodos |
| **Prerequisitos** | Ejercicios 01 y 02                                        |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Construir una imagen y publicarla en el registro del laboratorio
- ✅ Ver el fallo de desplegar una imagen que no está en un registro
- ✅ Conectar servicios con una red overlay y resolverlos por DNS
- ✅ Comprobar el routing mesh y el reparto de carga

---

## 📝 Instrucciones

### Parte 1: La aplicación (10 min)

En **tu máquina**, dentro de `swarm-lab/` (la carpeta `workspace/` está montada en `manager1`):

```bash
mkdir -p workspace/hello
```

**`workspace/hello/app.py`**:

```python
import os
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = os.getenv("APP_VERSION", "1.0")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok\n")
            return
        body = (
            f"version={VERSION} "
            f"contenedor={socket.gethostname()} "
            f"nodo={os.getenv('NODE_NAME', 'desconocido')}\n"
        )
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


HTTPServer(("", 8080), Handler).serve_forever()
```

**`workspace/hello/Dockerfile`**:

```dockerfile
# TODO: revisa cada línea; ¿qué hace HEALTHCHECK sin curl instalado?
FROM python:3.12-slim

RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --shell /bin/false --no-create-home appuser

WORKDIR /app
COPY --chown=appuser:appgroup app.py .
USER appuser

EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"]

CMD ["python", "app.py"]
```

---

### Parte 2: Sin registro no hay clúster (10 min)

```bash
docker compose exec manager1 sh
cd /workspace/hello
docker build -t hello:1.0 .
docker service create --name prueba --replicas 3 hello:1.0
# image hello:1.0 could not be accessed on a registry to record its digest. ...
docker service ps prueba --no-trunc --format '{{.Node}} {{.CurrentState}} {{.Error}}'
# manager1 Running ...
# worker1  Rejected ... "pull access denied for hello, repository does not exist ..."
```

Solo arranca la réplica del nodo donde se construyó.

```bash
docker service rm prueba
```

---

### Parte 3: Build → push → deploy (10 min)

```bash
docker build -t registry:5000/hello:1.0 .
docker push registry:5000/hello:1.0

docker network create --driver overlay app-net

docker service create --name web --replicas 3 \
  --network app-net \
  --publish published=8080,target=8080 \
  --env NODE_NAME="{{.Node.Hostname}}" \
  registry:5000/hello:1.0

docker service ps web
docker service inspect web --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}'
# registry:5000/hello:1.0@sha256:...   ← fijada por digest
exit
```

---

### Parte 4: Routing mesh (10 min)

Desde **tu máquina** (solo `manager1` tiene el puerto mapeado al host):

```bash
for i in 1 2 3 4 5 6; do curl -s localhost:8080; done
# version=1.0 contenedor=82e67040d263 nodo=worker1
# version=1.0 contenedor=e0d23adca46d nodo=worker2
# version=1.0 contenedor=6ce298bea70b nodo=manager1
# ...
```

Todas las peticiones entran por `manager1`, pero las responden réplicas de **los tres** nodos.

Ahora reduce a una réplica y comprueba que un nodo **sin** réplicas también responde:

```bash
docker compose exec manager1 docker service scale web=1
docker compose exec manager1 docker service ps web --format '{{.Node}}'
# worker2   (por ejemplo)
docker compose exec worker1 wget -qO- localhost:8080
# version=1.0 ... nodo=worker2   ← worker1 no tiene réplica y aun así responde
```

---

### Parte 5: DNS entre servicios (15 min)

```bash
docker compose exec manager1 sh
docker service scale web=3
docker service create --name cliente --network app-net alpine:3.21 sleep infinity
docker service ps cliente --format '{{.Node}}'     # Anota el nodo
exit
```

Entra en el nodo donde corre `cliente` (por ejemplo `worker1`):

```bash
docker compose exec worker1 sh
C=$(docker ps -q --filter name=cliente)

docker exec $C getent hosts web       # Una IP: la VIP
docker exec $C nslookup tasks.web     # Tres IPs: una por réplica
docker exec $C wget -qO- web:8080     # Responde una réplica, quizá de otro nodo
exit
```

**TODO**: ejecuta `wget -qO- web:8080` varias veces. ¿Cambia el nodo que responde? Relaciónalo con la VIP.

### Limpieza

```bash
docker compose exec manager1 docker service rm web cliente
```

---

## ✅ Checklist de Verificación

- [ ] Sin registro, las réplicas en otros nodos quedan `Rejected`
- [ ] `registry:5000/hello:1.0` desplegada en 3 nodos
- [ ] `curl localhost:8080` muestra respuestas de varios nodos
- [ ] Un nodo sin réplicas responde en el puerto publicado
- [ ] `web` resuelve a una VIP y `tasks.web` a 3 IPs

---

## 🔗 Siguiente Paso

[→ Proyecto: HelloCluster](../../3-proyecto/README.md)
