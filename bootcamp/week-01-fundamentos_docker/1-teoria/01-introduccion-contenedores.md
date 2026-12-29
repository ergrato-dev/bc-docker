# Qué problema resuelven los contenedores

> Un programa casi nunca viaja solo: necesita un intérprete, unas bibliotecas, unas variables y unos
> archivos en su sitio. Un contenedor empaqueta todo eso con el programa para que lo que funciona en
> tu equipo funcione igual en otro.

## 🎯 Objetivos

Al terminar este archivo eres capaz de:

- Explicar por qué un programa que funciona en un equipo falla en otro
- Distinguir una imagen de un contenedor con un ejemplo propio
- Decir qué garantiza un contenedor y qué no
- Reconocer cuándo un contenedor no es la herramienta adecuada

## 1. Qué problema resuelve

Imagina que terminas una aplicación en tu portátil y la pasas a una compañera. En el tuyo funciona. En
el suyo aparece un error que nunca habías visto. El código es el mismo, así que la diferencia está en
todo lo que rodea al código:

| Qué cambia entre equipos | Ejemplo de fallo |
|---|---|
| Versión del intérprete o del motor | Tu código usa una función que su versión todavía no tiene |
| Bibliotecas del sistema | Falta `libpq` y el conector de PostgreSQL no carga |
| Variables de entorno | Tu terminal define `DATABASE_URL` desde hace meses y ya no lo recuerdas |
| Servicios instalados | Ella tiene PostgreSQL 14 en el puerto 5432 y tú el 18 |
| Rutas y permisos | El programa escribe en una carpeta que en su equipo es de otro usuario |

Hay tres formas de atacar esto:

1. **Documentarlo**: un README con los veinte pasos de instalación. Funciona hasta que alguien se salta
   uno, o hasta que el paso 7 deja de ser cierto.
2. **Automatizarlo**: un script que instala todo. Mejora, pero el script modifica un equipo que ya tiene
   otras cosas instaladas. Dos proyectos que piden versiones distintas del mismo servicio chocan.
3. **Empaquetarlo**: entregar el programa junto con su sistema de archivos completo, y ejecutarlo
   separado del resto del equipo. Eso es un contenedor.

La tercera opción cambia la pregunta. Ya no es «¿tienes instalado lo necesario?», sino «¿puedes ejecutar
contenedores?».

### Por qué ahora y no hace treinta años

La idea de separar procesos en un mismo sistema es antigua: `chroot` existe en Unix desde 1979 y
cambia la carpeta que un proceso ve como raíz. Linux fue sumando piezas durante los años 2000 hasta tener
aislamiento suficiente. Lo que aportó Docker en 2013 fue hacerlo cómodo: un formato para empaquetar, un
sitio donde publicar y un comando para ejecutar.

## 2. Cómo funciona

### Imagen y contenedor

Son las dos palabras que más se confunden, y todo lo demás depende de ellas.

- Una **imagen** es un paquete de solo lectura: un sistema de archivos más unas instrucciones de arranque
  (qué programa ejecutar, con qué variables, con qué usuario). No se ejecuta: se guarda y se copia.
- Un **contenedor** es una ejecución de esa imagen: uno o más procesos que ven ese sistema de archivos,
  más una capa propia donde pueden escribir.

De una imagen salen tantos contenedores como quieras, y cada uno tiene su propia capa de escritura. Lo que
un contenedor escribe no llega a la imagen ni a los demás contenedores.

| | Imagen | Contenedor |
|---|---|---|
| Qué es | Un paquete guardado | Procesos en ejecución, o parados |
| Se puede modificar | No: se construye otra | Sí, en su capa de escritura |
| Se identifica por | Nombre, etiqueta y digest | Nombre e ID |
| Se comparte | Publicándola en un registro | No se comparte: se crea otro desde la imagen |
| Cuando lo borras | Pierdes el paquete local; lo puedes volver a descargar | Pierdes lo que escribió en su capa |

Si programas con clases, la imagen se parece a la clase y el contenedor al objeto.

### Un contenedor es un proceso

No hay un sistema operativo arrancando dentro. Cuando ejecutas `docker run`, Docker prepara un entorno
aislado y lanza en él **un proceso**. El contenedor vive mientras vive ese proceso principal:

- Si el proceso termina, el contenedor se detiene.
- Si el proceso es un servidor que no termina nunca, el contenedor sigue en marcha.

De ahí sale la sorpresa más habitual del primer día: arrancas una imagen de Alpine, no ves nada y el
contenedor ya está parado. No falló. Su proceso era una shell sin nadie que le escribiera, y terminó. Lo
comprobarás en la [práctica 05](../2-practicas/05-diagnosticar-contenedores.md).

### Desechable por diseño

Como la imagen guarda todo lo necesario para arrancar, un contenedor se puede borrar y crear de nuevo en
menos de un segundo. Esto cambia la forma de trabajar:

- No entras a un contenedor a arreglarlo a mano: cambias la receta y creas otro.
- No actualizas el programa de dentro: arrancas una imagen con la versión nueva.
- Los datos que importan no se dejan en la capa de escritura. Van a un volumen, que verás en la semana 06.

### Qué garantiza y qué no

| Un contenedor te da | Un contenedor no te da |
|---|---|
| El mismo sistema de archivos en cualquier equipo con la misma arquitectura | El mismo kernel: usa el del equipo que lo ejecuta |
| Versiones distintas del mismo servicio, a la vez, sin chocar | Datos que sobrevivan al borrado, si no los guardas fuera |
| Límites de memoria y CPU, si los pides | Límites por defecto: sin pedirlos no hay ninguno |
| Separación razonable entre procesos | Una frontera de seguridad como la de una máquina virtual |

La primera fila tiene letra pequeña: una imagen para procesadores `amd64` no corre de forma nativa en un
Mac con procesador ARM. Las imágenes oficiales suelen publicarse para varias arquitecturas y Docker elige
la tuya sin que hagas nada.

### Para qué se usa

- **Desarrollo**: levantas PostgreSQL y Valkey en segundos, y los borras al terminar sin dejar rastro en
  el sistema. Es el proyecto de esta semana.
- **Pruebas**: cada ejecución arranca con una base de datos vacía y conocida.
- **Entrega**: lo que se probó es exactamente el paquete que se despliega.
- **Producción**: varias copias iguales detrás de un balanceador, que se reemplazan en lugar de repararse.

## 3. Cómo se usa

Estos comandos muestran la idea completa. No necesitas entender todavía cada opción: las verás en la
[teoría 05](05-comandos-esenciales.md).

El mismo equipo puede ejecutar a la vez el sistema de archivos de otra distribución:

```bash
grep PRETTY_NAME /etc/os-release
# PRETTY_NAME="Ubuntu 22.04.5 LTS"
docker run --rm alpine:3.25.1 grep PRETTY_NAME /etc/os-release
# PRETTY_NAME="Alpine Linux v3.25"
```

La primera línea es el equipo; la segunda, un contenedor. En ningún momento instalaste Alpine: descargaste
su sistema de archivos y ejecutaste `grep` dentro de él.

Lo que un contenedor escribe no aparece en el siguiente, aunque los dos salgan de la misma imagen:

```bash
docker run --rm alpine:3.25.1 sh -c 'echo borrador > /note.txt; cat /note.txt'
# borrador
docker run --rm alpine:3.25.1 cat /note.txt
# cat: can't open '/note.txt': No such file or directory
```

### Cuándo no usar un contenedor

- Un script de un solo archivo que ya corre con lo que trae el sistema. Empaquetarlo es trabajo sin
  beneficio.
- Un programa que necesita otro kernel o un controlador propio. Ahí hace falta una máquina virtual.
- Aislar código que no es de fiar. Un contenedor por defecto comparte kernel contigo; la
  [teoría 02](02-docker-vs-vm.md) explica por qué importa.

Verificado con Docker 29.10.2, diciembre de 2026.

## 4. Antipatrones

| Antipatrón | Por qué duele | En su lugar |
|---|---|---|
| Tratar el contenedor como un servidor: entrar, instalar paquetes y no volver a tocarlo | Nadie sabe repetir lo que hiciste, y se pierde al recrearlo | Escribe los pasos en un script o, desde la semana 02, en un `Dockerfile` |
| Meter la aplicación, la base de datos y la caché en un solo contenedor | No puedes actualizar, reiniciar ni leer los logs de una pieza sin afectar a las otras | Un servicio por contenedor, unidos por una red |
| Guardar datos importantes en la capa de escritura | Se borran con el contenedor | Un volumen (semana 06) |
| Decir «está en Docker, así que es seguro» | El aislamiento reduce riesgos, no los elimina | Trata cada imagen como un programa que descargas de internet |

## ✅ Checklist de Verificación

- [ ] Sé nombrar tres diferencias entre equipos que rompen un programa aunque el código sea el mismo
- [ ] Sé explicar la diferencia entre imagen y contenedor sin usar la palabra «Docker»
- [ ] Sé por qué un contenedor se detiene cuando termina su proceso principal
- [ ] Sé qué se pierde al borrar un contenedor y qué se conserva
- [ ] Sé decir dos cosas que un contenedor no garantiza
- [ ] Sé dar un ejemplo en el que no usaría contenedores

---

| ← Anterior | Siguiente → |
|:---|---:|
| [Semana 01 — Fundamentos de Docker](../README.md) | [Contenedor frente a máquina virtual](02-docker-vs-vm.md) |
