# 🖥️ Clúster y Nodos

<p align="center">
  <img src="../0-assets/02-cluster-nodos.svg" alt="Managers con Raft y workers en un clúster Swarm" width="800">
</p>

## Crear el Clúster

```bash
# En el primer servidor: se convierte en manager y líder
docker swarm init --advertise-addr 192.168.10.11
```

`--advertise-addr` es la IP por la que **los demás nodos** llegarán a este. Si el servidor tiene varias interfaces, indícala siempre; sin ella Docker puede elegir una equivocada.

La salida muestra el comando para unir workers:

```bash
docker swarm join --token SWMTKN-1-xxxx 192.168.10.11:2377
```

---

## Unir Nodos con Tokens

Hay **dos tokens**: uno para unir workers y otro para unir managers.

```bash
# En el manager: mostrar el comando de unión
docker swarm join-token worker
docker swarm join-token manager

# En cada servidor nuevo
docker swarm join --token <TOKEN> 192.168.10.11:2377

# Rotar un token filtrado (los nodos ya unidos no se ven afectados)
docker swarm join-token --rotate worker
```

> 🔐 El token de manager da control total del clúster. Trátalo como una contraseña de administrador.

---

## Puertos Necesarios entre Nodos

| Puerto     | Protocolo | Uso                                        |
| ---------- | --------- | ------------------------------------------ |
| **2377**   | TCP       | Gestión del clúster (solo hacia managers)  |
| **7946**   | TCP y UDP | Descubrimiento y comunicación entre nodos  |
| **4789**   | UDP       | Tráfico de redes overlay (VXLAN)           |
| ESP (IP 50) | —        | Solo si usas overlay cifrada               |

Si un firewall corta alguno, el clúster se forma pero las redes overlay o el routing mesh fallan de forma confusa. Es lo **primero** que hay que revisar.

---

## Gestionar Nodos

```bash
docker node ls
# ID          HOSTNAME   STATUS  AVAILABILITY  MANAGER STATUS  ENGINE VERSION
# ed5s3... *  manager1   Ready   Active        Leader          29.10.0
# a5js8...    worker1    Ready   Active                        29.10.0
# frl1w...    worker2    Ready   Active                        29.10.0

docker node inspect worker1 --pretty   # Detalle legible
docker node promote worker1            # worker → manager
docker node demote worker1             # manager → worker
docker node rm worker2                 # Quitar un nodo (antes: docker swarm leave en él)
```

El `*` marca el nodo al que estás conectado.

### Disponibilidad

| Estado     | Efecto                                                              |
| ---------- | ------------------------------------------------------------------- |
| **Active** | Recibe tareas nuevas                                                |
| **Pause**  | No recibe tareas nuevas; las actuales siguen                        |
| **Drain**  | No recibe tareas y las actuales se **mueven** a otros nodos         |

```bash
# Mantenimiento: vaciar el nodo, actualizarlo y devolverlo
docker node update --availability drain worker1
docker node update --availability active worker1
```

> ⚠️ Al reactivar un nodo, Swarm **no** mueve tareas de vuelta. Se rebalancea con el siguiente despliegue o con `docker service update --force <servicio>`.

### Labels de nodo

Etiquetas libres para decidir dónde corre cada servicio (semana 10):

```bash
docker node update --label-add zona=a --label-add ssd=true worker1
docker node inspect worker1 --format '{{ .Spec.Labels }}'
# map[ssd:true zona:a]
```

---

## Managers y Quórum Raft

Los managers replican el estado del clúster con **Raft**. Para cambiar algo, una **mayoría** de managers debe estar de acuerdo. Si se pierde la mayoría (el **quórum**), los servicios siguen corriendo, pero no se puede crear, escalar ni actualizar nada.

| Managers | Mayoría necesaria | Fallos tolerados |
| -------- | ----------------- | ---------------- |
| 1        | 1                 | 0                |
| 2        | 2                 | 0 ⚠️             |
| 3        | 2                 | 1                |
| 5        | 3                 | 2                |
| 7        | 4                 | 3                |

Reglas prácticas:

- ✅ **Número impar**: 3 managers en producción, 5 si el clúster es crítico
- ❌ **2 managers es peor que 1**: dobla las máquinas y sigue sin tolerar ningún fallo
- ❌ Más de 7 managers ralentiza el consenso sin ganar mucho
- ✅ Reparte los managers en máquinas (o salas) distintas

```bash
# Manager dedicado: sin tareas de aplicación
docker node update --availability drain manager1
```

---

## Rangos de Red del Clúster

Swarm asigna a las redes overlay subredes de `10.0.0.0/8` por defecto. Si la red de la organización ya usa ese rango, habrá IPs duplicadas y conexiones que "desaparecen". Se fija al crear el clúster:

```bash
docker swarm init --advertise-addr 192.168.10.11 \
  --default-addr-pool 172.30.0.0/16 --default-addr-pool-mask-length 24
```

> 💡 Consulta con quien administra la red **antes** de `swarm init`. Cambiarlo después obliga a recrear el clúster.

---

## Laboratorio Multinodo en una Máquina

Para practicar sin varios servidores, el bootcamp usa **Docker-in-Docker (DinD)**: cada nodo es un contenedor `docker:dind` con su propio Docker Engine. Lo montarás en el ejercicio 01.

| Opción               | Ventaja                         | Limitación                         |
| -------------------- | ------------------------------- | ---------------------------------- |
| **DinD (bootcamp)**  | Solo necesita Docker            | Contenedores `privileged`; solo laboratorio |
| VMs (Multipass, VirtualBox) | Igual que producción     | Más RAM y CPU                      |
| Play with Docker     | Nada que instalar               | Sesiones de 4 horas, depende de internet |

---

## ✅ Resumen

- `docker swarm init` crea el clúster; `join` con token une nodos
- Abre 2377/tcp, 7946/tcp+udp y 4789/udp entre nodos
- `drain` vacía un nodo para mantenimiento
- Usa 3 o 5 managers: el quórum exige mayoría

---

## 📚 Referencias

- [Create a swarm](https://docs.docker.com/engine/swarm/swarm-tutorial/create-swarm/)
- [Manage nodes in a swarm](https://docs.docker.com/engine/swarm/manage-nodes/)
- [Raft consensus in Swarm mode](https://docs.docker.com/engine/swarm/raft/)

---

## 📚 Siguiente Tema

[→ 03. Servicios y Tareas](./03-servicios.md)
