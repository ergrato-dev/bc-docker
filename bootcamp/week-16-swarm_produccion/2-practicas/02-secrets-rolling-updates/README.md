# 💻 Ejercicio 02: Secrets, Configs y Rolling Updates

## 📋 Información del Ejercicio

| Atributo          | Valor                                                         |
| ----------------- | ------------------------------------------------------------- |
| **Duración**      | 55 minutos                                                    |
| **Nivel**         | Intermedio                                                    |
| **Objetivos**     | Gestionar datos sensibles y actualizar sin cortes ni sustos   |
| **Prerequisitos** | Ejercicio 01                                                  |

---

## 🎯 Objetivos de Aprendizaje

- ✅ Crear secrets y configs del clúster y usarlos en un stack
- ✅ Actualizar con `start-first` sin errores visibles para los clientes
- ✅ Ver un rollback automático ante una versión defectuosa
- ✅ Rotar un secret con nombres versionados

---

## 📝 Instrucciones

### Parte 1: Versiones de la imagen (10 min)

En tu máquina, dentro de `swarm-lab/`:

```bash
mkdir -p workspace/versiones && cd workspace/versiones
```

**`Dockerfile.v2`** (nueva versión correcta):

```dockerfile
FROM registry:5000/hello:1.0
ENV APP_VERSION=2.0
```

**`Dockerfile.roto`** (versión con un fallo: su healthcheck nunca pasa):

```dockerfile
FROM registry:5000/hello:1.0
ENV APP_VERSION=3.0
HEALTHCHECK --interval=5s --timeout=2s --retries=2 CMD ["false"]
```

```bash
cd ../..
docker compose exec manager1 sh
cd /workspace/versiones
docker build -t registry:5000/hello:2.0 -f Dockerfile.v2 . && docker push registry:5000/hello:2.0
docker build -t registry:5000/hello:3.0 -f Dockerfile.roto . && docker push registry:5000/hello:3.0
```

---

### Parte 2: Secret y config (10 min)

```bash
printf 'token-v1-lab' | docker secret create api_token_v1 -
echo 'nivel_log=info' > app.conf
docker secret ls
docker secret inspect api_token_v1 --format '{{.Spec.Name}} {{.CreatedAt}}'   # Nunca muestra el valor
```

**`/workspace/versiones/stack.yml`** (créalo desde tu máquina en `workspace/versiones/`):

```yaml
services:
  web:
    image: registry:5000/hello:${WEB_VERSION:-1.0}
    environment:
      NODE_NAME: "{{.Node.Hostname}}"
    ports:
      - "8080:8080"
    secrets:
      - api_token
    configs:
      - source: app_conf
        target: /etc/app.conf
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 5s
        order: start-first
        failure_action: rollback
        monitor: 20s
      rollback_config:
        parallelism: 1
        order: start-first

secrets:
  api_token:
    external: true
    name: api_token_v1

configs:
  app_conf:
    file: ./app.conf
    name: app_conf_v1
```

```bash
docker stack deploy --detach=false -c stack.yml app
docker config ls                       # app_conf_v1 creada por el stack
```

Comprueba dónde quedan los datos dentro de una réplica (en el nodo donde corra, por ejemplo `manager1`):

```bash
C=$(docker ps -q --filter name=app_web | head -1)
docker exec $C cat /run/secrets/api_token     # token-v1-lab
docker exec $C cat /etc/app.conf              # nivel_log=info
docker exec $C env | grep -i token            # Nada: no está en el entorno
docker exec $C grep secrets /proc/mounts      # tmpfs /run/secrets/api_token tmpfs ro,... → en memoria
```

---

### Parte 3: Actualización sin cortes (15 min)

Abre **otra terminal** en tu máquina y deja tráfico continuo:

```bash
ok=0; err=0
while true; do
  if curl -sf -m 2 localhost:8080 >/dev/null; then ok=$((ok+1)); else err=$((err+1)); fi
  printf "\rok=%d err=%d" $ok $err; sleep 0.2
done
```

En `manager1`:

```bash
WEB_VERSION=2.0 docker stack deploy --detach=false -c stack.yml app
docker service ps app_web --format '{{.Name}} {{.Image}} {{.CurrentState}}'
```

En la otra terminal el contador `err` debe seguir en **0**, y `curl localhost:8080` debe mostrar `version=2.0`.

**TODO**: cambia `order: start-first` por `stop-first`, vuelve a 1.0 (`WEB_VERSION=1.0`) y repite. ¿Aparecen errores? ¿Por qué?

---

### Parte 4: Versión rota y rollback automático (10 min)

```bash
WEB_VERSION=3.0 docker stack deploy -c stack.yml app
watch -n 2 "docker service ps app_web --format '{{.Name}} {{.Image}} {{.CurrentState}}' | head -8"
# Ctrl+C cuando ya no cambie (1-2 minutos)

docker service inspect app_web --format '{{.UpdateStatus.State}} | {{.UpdateStatus.Message}}'
# rollback_completed | rollback completed
```

`curl localhost:8080` sigue respondiendo con la versión anterior. Ahora redespliega **sin** variable:

```bash
docker stack deploy -c stack.yml app      # WEB_VERSION vacío → 1.0 por defecto
```

**TODO**: ¿qué habría pasado si hubieras redesplegado con `WEB_VERSION=3.0` otra vez?

---

### Parte 5: Rotar el secret (10 min)

```bash
printf 'token-v2-lab' | docker secret create api_token_v2 -
sed -i 's/name: api_token_v1/name: api_token_v2/' stack.yml
docker stack deploy --detach=false -c stack.yml app

C=$(docker ps -q --filter name=app_web | head -1)
docker exec $C cat /run/secrets/api_token     # token-v2-lab

docker secret rm api_token_v1                 # Ya nadie lo usa
docker secret rm api_token_v2                 # Falla: está en uso
# Error response from daemon: rpc error: ... secret 'api_token_v2' is in use by the following service: app_web
```

### Limpieza

```bash
docker stack rm app
exit
```

---

## ✅ Checklist de Verificación

- [ ] El secret está en `/run/secrets/api_token` y no en el entorno
- [ ] Actualización a 2.0 con `err=0` en el bucle de `curl`
- [ ] La versión 3.0 se revirtió sola (`rollback_completed`)
- [ ] Rotación `api_token_v1` → `api_token_v2` sin tocar el servicio a mano
- [ ] Sabes por qué no se puede borrar un secret en uso

---

## 🔗 Siguiente Ejercicio

[→ Ejercicio 03: Placement y Operación](../03-placement-operacion/README.md)
