# 🛠️ Operación del Clúster

<p align="center">
  <img src="../0-assets/05-operacion-cluster.svg" alt="Mantenimiento, backup del estado Raft y autolock" width="800">
</p>

## Mantenimiento de un Nodo

```bash
# 1. Vaciar el nodo: sus tareas pasan a otros
docker node update --availability drain worker1
docker node ps worker1                       # Esperar a que no quede nada Running

# 2. Mantenimiento: parches del SO, actualizar Docker, reiniciar...

# 3. Devolverlo al clúster
docker node update --availability active worker1

# 4. Rebalancear (opcional): Swarm no mueve tareas de vuelta por sí solo
docker service update --force shop_api
```

Para actualizar Docker Engine en todo el clúster: **workers primero**, de uno en uno, y después los managers, también de uno en uno para no perder el quórum.

---

## Copia de Seguridad del Estado

El estado del clúster (servicios, redes, secrets, configs) vive en `/var/lib/docker/swarm/` de cada manager. Los **datos** de las aplicaciones (volúmenes) se respaldan aparte, como en la semana 05.

```bash
# En un manager que NO sea el líder (el clúster sigue funcionando con el resto)
sudo systemctl stop docker
sudo tar -czf /backup/swarm-$(date +%F).tar.gz -C /var/lib/docker swarm
sudo systemctl start docker
```

> ⚠️ Si el clúster tiene **autolock**, el backup está cifrado: guarda también la clave de desbloqueo, o el backup no sirve.

### Restaurar (desastre total)

```bash
sudo systemctl stop docker
sudo rm -rf /var/lib/docker/swarm
sudo tar -xzf /backup/swarm-2026-11-28.tar.gz -C /var/lib/docker
sudo systemctl start docker
docker swarm init --force-new-cluster      # Clúster de 1 manager con el estado restaurado
# Después: unir de nuevo workers y managers
```

`--force-new-cluster` también sirve si se ha perdido el quórum para siempre (por ejemplo, 2 de 3 managers destruidos): se ejecuta en el manager superviviente.

---

## Autolock

Los managers guardan en disco las claves que cifran el log Raft (y con él, los secrets). Con **autolock**, esas claves se cifran a su vez y un manager reiniciado **no arranca** hasta que alguien lo desbloquea:

```bash
docker swarm update --autolock=true
# To unlock a swarm manager after it restarts, run the `docker swarm unlock`
# command and provide the following key:
#     SWMKEY-1-...

# Tras reiniciar un manager
docker node ls
# Error response from daemon: Swarm is encrypted and needs to be unlocked before it can be used.
docker swarm unlock                 # Pide la clave
docker swarm unlock-key             # Ver la clave actual (desde un manager desbloqueado)
docker swarm unlock-key --rotate    # Rotarla
```

| Sin autolock                                  | Con autolock                                    |
| --------------------------------------------- | ----------------------------------------------- |
| Quien copia el disco de un manager lee los secrets | El disco robado no sirve sin la clave      |
| Los managers se recuperan solos al reiniciar  | Hace falta una persona (o automatización) con la clave |

---

## Certificados

Swarm cifra toda comunicación entre nodos con **TLS mutuo** y una CA propia. Los certificados de nodo se renuevan solos (por defecto cada 90 días).

```bash
docker swarm update --cert-expiry 720h      # Renovar cada 30 días
docker swarm ca --rotate                    # Rotar la CA si se compromete
```

---

## Observar el Clúster

```bash
docker node ls                                  # ¿Todos Ready? ¿Hay líder?
docker service ls                               # ¿Réplicas X/X?
docker service ps <servicio> --no-trunc         # ¿Por qué falla una tarea?
docker service logs -f --since 10m <servicio>   # Logs de todas las réplicas
docker system events --filter type=service      # Eventos en tiempo real
```

Para producción conviene un **servicio global** de métricas y logs en cada nodo (por ejemplo, un agente de Prometheus o de logs), que el modo `global` despliega solo en nodos nuevos.

### Guía rápida de problemas

| Síntoma                              | Revisar                                             |
| ------------------------------------ | --------------------------------------------------- |
| Servicio en `0/N`, tareas `Rejected` | Imagen en registro, `--with-registry-auth`         |
| Tareas `Pending`                     | Constraints, reservas, nodos en `drain`            |
| Tareas reiniciando en bucle          | Healthcheck (heredado o incorrecto), logs           |
| Servicios no se ven entre nodos      | Puertos 7946/4789, subredes, MTU                    |
| `The swarm does not have a leader`   | Quórum perdido: recuperar managers o `--force-new-cluster` |

---

## ¿Cuándo Pasar a Kubernetes?

Swarm cubre bien clústeres de pocos nodos con equipos que ya usan Docker. Considera Kubernetes cuando necesites:

- Autoescalado según carga (HPA) o de nodos
- Operadores para bases de datos y servicios con estado complejos
- Políticas de red finas, multi-tenancy o RBAC detallado por equipo
- Un ecosistema amplio (Helm, service mesh, GitOps) o un servicio gestionado en la nube

Lo aprendido aquí (imágenes, healthchecks, secrets, rolling updates, placement) se traslada casi uno a uno.

---

## ✅ Resumen

- `drain` → mantenimiento → `active` → `--force` para rebalancear
- Backup de `/var/lib/docker/swarm` en un manager parado; restaurar con `--force-new-cluster`
- Autolock protege los secrets en disco a cambio de desbloquear a mano
- `docker service ps --no-trunc` es la primera herramienta de diagnóstico

---

## 📚 Referencias

- [Administer and maintain a swarm of Docker Engines](https://docs.docker.com/engine/swarm/admin_guide/)
- [Lock your swarm to protect its encryption key](https://docs.docker.com/engine/swarm/swarm_manager_locking/)
- [Manage swarm security with PKI](https://docs.docker.com/engine/swarm/how-swarm-mode-works/pki/)

---

## 📚 Siguiente Paso

[→ Ejercicio 01: Primer Stack](../2-ejercicios/01-primer-stack/README.md)
