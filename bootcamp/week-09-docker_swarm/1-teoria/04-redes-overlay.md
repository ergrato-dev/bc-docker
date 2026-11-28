# 🌐 Redes Overlay y Routing Mesh

<p align="center">
  <img src="../0-assets/04-redes-overlay.svg" alt="Routing mesh: cualquier nodo recibe el tráfico y lo reparte entre réplicas" width="800">
</p>

## Redes Overlay

En la semana 04 viste que `bridge` solo conecta contenedores **del mismo host**. Una red **overlay** crea una red virtual que atraviesa todos los nodos del clúster: dos contenedores en máquinas distintas se ven como si estuvieran en el mismo switch.

```bash
docker network create --driver overlay app-net

docker service create --name api --network app-net registry:5000/api:1.0
docker service create --name db  --network app-net postgres:16-alpine
```

La red solo aparece en un worker cuando una tarea conectada a ella se ejecuta allí.

### Opciones útiles

| Opción                 | Efecto                                                           |
| ---------------------- | ---------------------------------------------------------------- |
| `--attachable`         | Permite conectar contenedores sueltos (`docker run --network`), útil para depurar |
| `--opt encrypted`      | Cifra el tráfico entre nodos (IPsec). Algo más de CPU; requiere protocolo ESP |
| `--internal`           | Sin salida a internet, como en la semana 08                      |
| `--subnet 172.30.5.0/24` | Fija la subred                                                 |

---

## Redes que Crea Swarm

| Red                 | Tipo    | Para qué                                                |
| ------------------- | ------- | ------------------------------------------------------- |
| `ingress`           | overlay | Transporta el tráfico de puertos publicados (routing mesh) |
| `docker_gwbridge`   | bridge  | Conecta las overlay de cada nodo con su red física      |

No se usan directamente para servicios: crea siempre tus propias redes overlay.

---

## Descubrimiento de Servicios (DNS)

Como en Compose, cada servicio se resuelve **por su nombre** dentro de la red:

```bash
# Desde una tarea de "api" (db con 2 réplicas)
getent hosts db
# 10.0.1.5   db           ← una sola IP: la VIP del servicio

nslookup tasks.db
# Address: 10.0.1.6       ← IP real de cada tarea
# Address: 10.0.1.7
```

| Nombre        | Devuelve                               |
| ------------- | -------------------------------------- |
| `db`          | Una **VIP** (IP virtual) estable       |
| `tasks.db`    | La IP de cada tarea en ejecución       |

La VIP no cambia aunque las tareas se reemplacen. Swarm balancea las conexiones a la VIP entre las réplicas sanas.

### endpoint_mode

| Modo              | Comportamiento                                            |
| ----------------- | --------------------------------------------------------- |
| `vip` (defecto)   | El nombre resuelve a una VIP; Swarm balancea               |
| `dnsrr`           | El nombre resuelve a todas las IPs; el cliente elige       |

`dnsrr` sirve cuando un balanceador propio (por ejemplo, Nginx o HAProxy) quiere ver cada réplica. No admite puertos publicados en modo ingress.

---

## Routing Mesh

Al publicar un puerto, **todos los nodos** lo abren, tengan o no réplicas del servicio:

```bash
docker service create --name web --replicas 2 -p 8080:80 nginx:1.30-alpine
```

```bash
curl http://worker2:8080   # Funciona aunque worker2 no tenga réplicas de "web"
```

El nodo que recibe la petición la reenvía por la red `ingress` a una réplica sana. Así un balanceador externo (o un DNS con varias IPs) puede apuntar a cualquier nodo.

### Modo host

```bash
docker service create --name web --mode global \
  --publish published=80,target=80,mode=host \
  nginx:1.30-alpine
```

| Modo de publicación | Puerto abierto en      | Ventaja                          | Limitación                       |
| ------------------- | ---------------------- | -------------------------------- | -------------------------------- |
| `ingress` (defecto) | Todos los nodos        | Cualquier nodo responde          | Se pierde la IP real del cliente |
| `host`              | Solo nodos con réplica | IP real del cliente, sin salto   | Una réplica por nodo y puerto    |

El modo `host` suele combinarse con `--mode global` para un proxy de entrada por nodo.

---

## Depurar la Red

```bash
docker network inspect app-net --format '{{range .Peers}}{{.Name}} {{.IP}}{{"\n"}}{{end}}'
docker network create -d overlay --attachable debug-net
docker run --rm -it --network debug-net alpine:3.21 sh
```

Si los servicios no se ven entre nodos, revisa en este orden:

1. Puertos 7946/tcp+udp y 4789/udp abiertos entre nodos
2. Subredes que no choquen con la red física (`--default-addr-pool`)
3. MTU: en VPN o nubes con MTU menor, `--opt com.docker.network.driver.mtu=1400`

---

## ✅ Resumen

- Overlay une contenedores de distintos hosts
- `servicio` resuelve a una VIP; `tasks.servicio` a cada réplica
- El routing mesh abre el puerto publicado en **todos** los nodos
- `mode=host` conserva la IP del cliente a cambio de flexibilidad

---

## 📚 Referencias

- [Overlay network driver](https://docs.docker.com/engine/network/drivers/overlay/)
- [Use swarm mode routing mesh](https://docs.docker.com/engine/swarm/ingress/)
- [Manage swarm service networks](https://docs.docker.com/engine/swarm/networking/)

---

## 📚 Siguiente Tema

[→ 05. Imágenes y Registro en el Clúster](./05-imagenes-registro.md)
