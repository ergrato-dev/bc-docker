# Práctica 05 — Diagnosticar contenedores que fallan

> Provocas seis averías a propósito y las resuelves siempre con el mismo método. El objetivo no es memorizar los
> errores: es dejar de probar cosas al azar.

**Tiempo estimado**: 1 h

## 🎯 Qué vas a conseguir

- Aplicar cuatro preguntas, en orden, a cualquier contenedor que falle
- Distinguir un fallo de Docker de un fallo del programa por el código de salida
- Encontrar la causa en los logs, en `inspect` o desde dentro
- Escribir un diagnóstico en una frase: síntoma, causa y prueba

## 📋 Antes de empezar

- [Práctica 04](04-aislamiento-por-dentro.md) terminada
- A mano, las [cuatro preguntas](../1-teoria/05-comandos-esenciales.md#1-qué-problema-resuelve) y la tabla de
  [códigos de salida](../1-teoria/05-comandos-esenciales.md#códigos-de-salida)
- La imagen de PostgreSQL descargada, para no esperar a mitad de la práctica:

```bash
docker pull -q postgres:18.7-alpine
# docker.io/library/postgres:18.7-alpine
```

En cada paso, **escribe tu hipótesis antes de seguir leyendo**. Luego la compruebas.

---

## Paso 1: El contenedor que no se queda

**Por qué**: es la avería más frecuente del principio, y no es una avería.

**Comando**:

```bash
docker run -d --name s01-exit alpine:3.25.1
# 1c038a12e6c2...
sleep 1; docker ps --filter name=s01-exit --format '{{.Names}}'
# (sin salida)
docker ps -a --filter name=s01-exit --format '{{.Names}} | {{.Command}} | {{.Status}}'
# s01-exit | "/bin/sh" | Exited (0) 1 second ago
```

El código es 0: el programa terminó bien. Era una shell sin teclado conectado, así que no tenía nada más que leer.

**Verifica**: dale un programa que dure y comprueba que se queda.

```bash
docker rm s01-exit
# s01-exit
docker run -d --name s01-exit alpine:3.25.1 sleep 600
# 5b1e0c7d9f42...
docker inspect s01-exit --format '{{.State.Status}}'
# running
```

---

## Paso 2: El programa que no existe

**Por qué**: un error de Docker llega envuelto en varias capas. La causa está al final de la línea.

**Comando**:

```bash
docker run -d --name s01-typo alpine:3.25.1 sleeep 60
# 327a1377e354...
# docker: Error response from daemon: failed to create task for container: [...]
# exec: "sleeep": executable file not found in $PATH
echo "código $?"
# código 127
```

**Verifica**: el contenedor existe, pero nunca arrancó. Por eso no tiene logs, y el motivo está en `inspect`.

```bash
docker ps -a --filter name=s01-typo --format '{{.Names}} | {{.Status}}'
# s01-typo | Created
docker logs s01-typo | wc -l
# 0
docker inspect s01-typo --format '{{.State.Error}}' | grep -o 'exec: .*'
# exec: "sleeep": executable file not found in $PATH
```

---

## Paso 3: La configuración que falta

**Por qué**: aquí Docker hace bien su trabajo y es el programa quien se niega a arrancar. Su explicación está en los logs.

**Comando**:

```bash
docker run -d --name s01-pg postgres:18.7-alpine
# 9111fbaf8676...
sleep 3
docker ps -a --filter name=s01-pg --format '{{.Names}} | {{.Status}}'
# s01-pg | Exited (1) 2 seconds ago
docker logs s01-pg 2>&1 | head -3
# Error: Database is uninitialized and superuser password is not specified.
#        You must specify POSTGRES_PASSWORD to a non-empty value for the
#        superuser. For example, "-e POSTGRES_PASSWORD=password" on "docker run".
```

Las variables se fijan al crear el contenedor, así que `docker start` no lo arregla: hay que recrearlo.

**Verifica**: `cambiame` es una contraseña de laboratorio. Nunca uses una así fuera de tu equipo.

```bash
docker rm -v s01-pg
# s01-pg
docker run -d --name s01-pg -e POSTGRES_PASSWORD=cambiame postgres:18.7-alpine
# 78c4d3cda2a0...
sleep 8
docker exec s01-pg pg_isready -h 127.0.0.1
# 127.0.0.1:5432 - accepting connections
```

Si responde `no response`, todavía está preparando los datos: espera unos segundos y repite.

---

## Paso 4: El puerto ocupado

**Por qué**: dos contenedores pueden usar el mismo puerto **dentro**, pero en tu equipo cada dirección y puerto se reparte
una sola vez.

**Comando**:

```bash
docker run -d --name s01-port1 -p 127.0.0.1:8080:80 nginx:1.30.9-alpine
# 891721bf4763...
docker run -d --name s01-port2 -p 127.0.0.1:8080:80 nginx:1.30.9-alpine
# 6f511a01dfbc...
# docker: Error response from daemon: failed to set up container networking: [...]
# Bind for 127.0.0.1:8080 failed: port is already allocated
echo "código $?"
# código 125
```

El 125 confirma que falló Docker antes de ejecutar nginx.

**Verifica**: averigua quién tiene el puerto y publica el segundo en otro. Solo cambia el lado izquierdo.

```bash
docker ps --filter publish=8080 --format '{{.Names}}'
# s01-port1
docker rm s01-port2
# s01-port2
docker run -d --name s01-port2 -p 127.0.0.1:8081:80 nginx:1.30.9-alpine
# a819491b0cf7...
sleep 1; curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8081/
# 200
```

---

## Paso 5: En marcha, pero no responde

**Por qué**: es la más engañosa. `docker ps` dice `Up`, los logs no muestran errores y aun así no hay página. Hay que mirar
desde dentro.

**Comando**:

```bash
docker run -d --name s01-wrong -p 127.0.0.1:8082:8080 nginx:1.30.9-alpine
# 881b1eb88b69...
sleep 1; curl -sS -m 3 http://127.0.0.1:8082/
# curl: (56) Recv failure: Connection reset by peer
docker port s01-wrong
# 8080/tcp -> 127.0.0.1:8082
docker exec s01-wrong netstat -ltn | grep '0.0.0.0:80'
# tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN
```

Compara las dos últimas salidas: envías el tráfico al 8080 del contenedor y nginx escucha en el 80. Publicar un puerto
no configura el programa.

**Verifica**: corrige el lado derecho.

```bash
docker rm -f s01-wrong
# s01-wrong
docker run -d --name s01-wrong -p 127.0.0.1:8082:80 nginx:1.30.9-alpine
# c3f0a5d1e8b7...
sleep 1; curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8082/
# 200
```

---

## Paso 6: Muerto sin decir nada

**Por qué**: un proceso que recibe `SIGKILL` no puede escribir un último mensaje. Los logs están vacíos y la pista está en
el estado que guarda Docker.

**Comando**:

```bash
docker run -d --name s01-oom --memory 32m --memory-swap 32m alpine:3.25.1 tail /dev/zero
# 2c71b0dd6192...
sleep 3
docker logs s01-oom | wc -l
# 0
docker inspect s01-oom --format 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
# exit=137 oom=true
```

**Verifica**: un 137 no siempre es memoria. Mata a mano otro contenedor y compara el segundo campo.

```bash
docker kill s01-exit
# s01-exit
docker inspect s01-exit --format 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
# exit=137 oom=false
```

---

## Paso 7: Escribir el diagnóstico

**Por qué**: explicar una avería en una frase te obliga a separar lo que viste de lo que supones. Es lo que te pedirán en la
rúbrica.

**Comando**: crea un archivo `diagnostico.md` en tu carpeta de trabajo con una fila por avería y complétalo con tus palabras.
La primera va de ejemplo:

```markdown
| Contenedor | Síntoma | Causa | Qué comando lo demuestra |
|---|---|---|---|
| s01-exit | No aparece en docker ps | Su proceso era una shell sin entrada y terminó | docker ps -a: Exited (0) |
| s01-typo | | | |
| s01-pg | | | |
| s01-port2 | | | |
| s01-wrong | | | |
| s01-oom | | | |
```

**Verifica**: ninguna celda vacía, y cada comando de la última columna enseña de verdad la causa, no solo el síntoma.

---

## ✅ Resultado

- [ ] Has resuelto las seis averías y sabes qué pregunta dio la pista en cada una
- [ ] Sabes cuándo mirar los logs y cuándo `inspect`
- [ ] Distingues un 137 por memoria de uno por `docker kill`
- [ ] Tienes `diagnostico.md` completo, escrito por ti

## 🧯 Si algo sale mal

| Síntoma | Causa | Solución |
|---|---|---|
| `Conflict. The container name ... is already in use` | Repites un paso sin haber borrado el contenedor | `docker rm -f` con ese nombre |
| El paso 4 falla ya con `s01-port1` | El 8080 lo usa otro programa tuyo | Cambia 8080 por 18080 en todo el paso |
| `pg_isready` responde `no response` durante más de un minuto | El equipo va justo de memoria o de disco | `docker logs s01-pg` y busca `ready to accept connections` |
| `oom=false` en el paso 6 | Miraste antes de que muriera, o faltó `--memory-swap` | Espera y repite el `inspect`; si sigue, recréalo |

## 🧹 Limpieza

Borra solo los contenedores que creaste aquí. `-v` elimina también el volumen anónimo de PostgreSQL.

```bash
docker rm -f -v s01-exit s01-typo s01-pg s01-port1 s01-port2 s01-wrong s01-oom
docker ps -a --filter name=s01- --format '{{.Names}}'
# (sin salida)
```

Conserva las imágenes de nginx y PostgreSQL: las usa el proyecto.

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Práctica 04 — Aislamiento por dentro](04-aislamiento-por-dentro.md) | [Proyecto — Entorno multiservicio](../3-proyecto/README.md) |
