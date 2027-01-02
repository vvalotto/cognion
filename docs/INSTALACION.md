# Instalar Cognión

> Guía única de instalación. Es la que lleva el paquete `cognion-X.Y.Z-instalacion.tar.gz` de cada versión.
> Estado: operativo (`US-10.2.2`). El camino del servidor con Docker (A) lo prueba el CI contra Docker real en `localhost` (desde el 2026-11-18: levanta, respalda,
> ensaya la restauración, despliega y hace rollback), pero **todavía no se ensayó en un servidor con dominio, certificado y firewall** (Issue #624). Los caminos B (local) y C (GCP) sí se probaron en instalaciones reales.

## 1. Qué camino elegir

| Camino | Cuándo | Qué necesita | Detalle |
|---|---|---|---|
| **A. Servidor Linux con Docker** | Un servidor de la facultad o cualquier Linux, accesible por un dominio | Docker con `compose`, un dominio, puertos 80 y 443 | Sección 3 |
| **B. Local, sin Docker** | Una sola máquina (la tuya) para una clase, en la red del aula | Python (`uv`), Node 22, PostgreSQL 14+ | Sección 4 |
| **C. Google Cloud (VM de prueba)** | La prueba de uso que se hizo en GCP | Cuenta de GCP y `gcloud` | Sección 5 |

Elegí A para un uso estable con alumnos. B sirve para una clase puntual sin servidor. C es el camino que ya se probó en una VM `e2-micro`.

## 2. Qué trae el paquete y cómo se versiona

- Una versión tiene la forma `X.Y.Z` (por ejemplo `1.0.0`); su etiqueta en Git es `vX.Y.Z` y la imagen es `ghcr.io/vvalotto/cognion:vX.Y.Z`
  (pública: se baja sin credenciales). **No existe la etiqueta `latest`**: siempre se instala una versión concreta.
- El paquete contiene este documento, `VERSION`, `CHANGELOG.md` y `deploy/servidor/`. El código fuente completo (que necesita el camino B y
  el C) es el archivo "Source code" de la misma Release de GitHub.
- La versión que corre se consulta en `GET /api/health` (campo `version`).

## 3. Camino A — servidor Linux con Docker

### 3.1 Requisitos
- Linux **x86_64** (la imagen se publica solo para esa arquitectura), con **Docker Engine** y el plugin **Docker Compose v2** (`docker compose version`).
  Esta guía no instala Docker: cada servidor tiene su política.
- Memoria: 2 GB recomendados (una VM de 1 GB alcanzó para una clase de prueba, pero con poco margen).
- Un **dominio** (por ejemplo `cognion.facultad.edu.ar`) con un registro DNS que apunte al servidor, y los **puertos 80 y 443** abiertos hacia Internet
  o hacia la red de los alumnos: Caddy obtiene y renueva el certificado HTTPS solo, y necesita llegar a ellos.
- Salida a Internet para bajar la imagen (`ghcr.io`) y, si se configura, para enviar emails.
- `rsync` y `cron`, y un destino fuera del servidor para la copia de los respaldos (sección 7).

### 3.2 Instalación
```bash
tar xzf cognion-1.0.0-instalacion.tar.gz
cd cognion-1.0.0/deploy/servidor
./preparar-env.sh cognion.facultad.edu.ar     # crea .env con secretos aleatorios (permisos 600)
./cognion.sh iniciar                          # baja la base, migra, arranca la aplicación y el proxy
./cognion.sh administrador                    # crea el primer Administrador (la contraseña se pide sin eco)
./cognion.sh estado                           # muestra servicios, versión y la salud
```
Después entrá a `https://<tu-dominio>/` con el Administrador y creá las materias, comisiones y docentes desde la interfaz.

**Sin dominio** (solo HTTP, por IP o nombre dentro de la red): `./preparar-env.sh --sin-dominio 10.0.0.15`. Es una variante: no hay HTTPS, así que las
contraseñas viajan sin cifrar por esa red. Si el puerto 80 está ocupado, `COGNION_HTTP_PORT=8080 ./preparar-env.sh --sin-dominio 10.0.0.15`.

**Puertos y memoria:** si el servidor ya usa el 80 o el 443, o querés acotar la memoria, descomentá y editá `COGNION_HTTP_PORT`, `COGNION_HTTPS_PORT`,
`COGNION_MEM_DB` y `COGNION_MEM_APP` en `.env` (con puertos distintos, ajustá también `FRONTEND_URL` y `CORS_ALLOWED_ORIGINS`).

### 3.3 Correo
Sin configurar, los emails (recuperar contraseña) quedan en el log: `./cognion.sh logs app`. Para enviarlos de verdad con Gmail y una contraseña de
aplicación: `./cognion.sh email` (pide los datos sin eco y prueba la conexión) y `./cognion.sh email probar <destino>`. Volver al modo consola:
`./cognion.sh email consola`. Con `ENTORNO=produccion` la aplicación **exige** el correo configurado y no arranca en modo consola; el valor por
defecto, `local`, es el que se probó.

Los correos salen **desde el mismo proceso, después de responder**: quien crea una actividad o pide recuperar la contraseña no espera al servidor de correo.
Un correo que falla se registra en el log y no se reintenta, y si la aplicación se cae justo después de responder ese correo se pierde. Al apagar la
aplicación se espera hasta 10 segundos a los envíos pendientes. El pedido de recuperar la contraseña se limita a 3 por correo y 10 por origen cada 15
minutos; el origen sale de `X-Forwarded-For`, que la aplicación solo acepta de los proxies de `FORWARDED_ALLOW_IPS` (el `docker-compose.yml` ya lo fija a la
red interna con Caddy): no lo cambies, o todos los pedidos aparecerán con el origen del proxy y se limitarán entre sí.

## 4. Camino B — local, sin Docker

1. Instalá `uv`, Node 22 y PostgreSQL 14+ (con `psql` y un rol con permiso para crear bases).
2. Bajá el "Source code" de la Release y descomprimilo; en esa carpeta: `uv sync`.
3. `cp .env.example .env` (el script solo toma de ahí el usuario y el host de PostgreSQL; si tu rol o contraseña no son los del ejemplo, editá
   `DATABASE_URL` en ese `.env`). Sin ese archivo `levantar.sh` se detiene con un aviso.
4. `scripts/local/levantar.sh --fondo` crea la base `cognion_local`, compila el frontend, migra, pide el primer Administrador y arranca el servidor; al final
   imprime la dirección que deben usar los alumnos. `scripts/local/detener.sh` lo detiene.
5. Respaldo y restauración: `scripts/local/respaldar.sh` (guarda en `~/CognionRespaldos`) y `scripts/local/restaurar.sh <archivo>` (ensayo; con
   `--sobre-local` reemplaza la base, pide escribir `RESTAURAR` y exige detener antes el servidor).
6. Actualizar: `scripts/local/detener.sh`, respaldar, descomprimir la versión nueva, `uv sync` y volver a ejecutar `levantar.sh --fondo` (reutiliza la
   base y su `.env.local`: copiá este último a la carpeta nueva; aplica las migraciones y no toca los datos). Para volver a la versión anterior
   después de una que trajo migraciones, el `levantar.sh` de la carpeta vieja falla al migrar: hay que restaurar el respaldo hecho antes de actualizar
   (`scripts/local/restaurar.sh <archivo> --sobre-local`).

El detalle (red del aula, emails, diagnóstico) está en `docs/plans/DESPLIEGUE-LOCAL.md` del código fuente.

## 5. Camino C — Google Cloud

La VM de prueba se crea y se opera con los scripts de `deploy/gcp/` (`aprovisionar.sh`, `desplegar.sh`, `destruir.sh`). Paso a paso, costos y
verificaciones: `docs/plans/DESPLIEGUE-GCP.md` y `ADR-025`, en el código fuente. Ese camino **no incluye** el respaldo del camino A.

## 6. Actualizar y volver atrás (camino A)

Una versión nueva trae la imagen **y los scripts**. `desplegar` cambia solo la imagen, así que primero se actualizan los scripts de la carpeta
instalada (la que tiene tu `.env` y tus `respaldos/`). Con el paquete nuevo descargado al lado de la instalación, reemplazando `X.Y.Z` por la versión:

```bash
tar xzf cognion-X.Y.Z-instalacion.tar.gz
```
```bash
cp -R cognion-X.Y.Z/deploy/servidor/. <carpeta-instalada>/deploy/servidor/
```
```bash
cd <carpeta-instalada>/deploy/servidor && ./cognion.sh desplegar ghcr.io/vvalotto/cognion:vX.Y.Z
```

La copia no toca `.env` ni `respaldos/`, que no vienen en el paquete; si editaste a mano `docker-compose.yml` o `Caddyfile`, guardalos antes.
Si falta este paso, los cambios de los scripts (por ejemplo, la copia externa de los respaldos) no llegan.

`desplegar` es un solo comando, pensado para terminar en menos de 10 minutos con menos de 2 sin servicio (`ADR-035`; sin medir en un servidor real). Baja la imagen, **hace un respaldo**, aplica las migraciones con la imagen nueva (la vieja sigue sirviendo), reemplaza la aplicación y espera a que
`/api/health` responda. Si la versión nueva no responde, vuelve sola a la anterior. Si el respaldo falla, no se toca nada.

`./cognion.sh rollback` vuelve a la versión anterior **solo en la imagen**: las migraciones ya aplicadas no se deshacen. Si una migración nueva dañó
datos, hay que restaurar el respaldo hecho justo antes (sección 7).

Después de volver atrás, la base conoce migraciones que la imagen vieja no trae: `iniciar`, `migrar` y `desplegar` lo avisan y siguen sin migrar.
Esto lo hacen los scripts actualizados: **no restaures los scripts viejos** al volver a una imagen anterior.

## 7. Respaldo y restauración (camino A)

- `./cognion.sh respaldar` (o `./respaldar.sh`) guarda un `pg_dump` verificado, con su `sha256`, en `./respaldos/`. Conserva los últimos 30
  (`COGNION_RESPALDOS_N`) y, además, la primera copia de cada mes durante 12 meses (`COGNION_RESPALDOS_MESES`). Carpeta distinta: `COGNION_RESPALDOS`.
- **El respaldo diario queda programado solo.** `./cognion.sh iniciar` y `./cognion.sh desplegar` dejan una línea en el `cron` del usuario que lo
  ejecuta (a las 3:00 de cada día; otro horario: `COGNION_RESPALDO_HORARIO="15 2 * * *"`). Es idempotente: volver a correrlos no la duplica. Para
  programarlo a mano: `./cognion.sh programar-respaldo`. El resultado de cada corrida queda en `respaldos/respaldar.log`. Si el servidor no tiene
  `crontab`, el comando avisa y hay que programar `./respaldar.sh` con el planificador que haya.
- **`./cognion.sh estado` vigila los respaldos:** informa cuándo se hizo el último y avisa si tiene más de 36 horas (`COGNION_RESPALDO_MAX_HORAS`),
  si no hay ninguno o si el respaldo diario no está programado. Miralo después de un corte de luz o de un cambio de servidor.
- **Configurá la copia fuera del servidor:** si el disco se rompe, se pierden la base y también las copias que estén en él. Agregá en `.env`
  `COGNION_COPIA_DESTINO=usuario@equipo:/carpeta` (otra máquina por SSH) o la carpeta de un disco montado. Después de cada respaldo se copian el
  respaldo y su `sha256` con `rsync`, junto con los anteriores que todavía no estén en el destino.
  1. Por SSH, el usuario del `cron` necesita una clave **sin contraseña** hacia el destino (`ssh-keygen` y `ssh-copy-id usuario@equipo`). Entrá una
     vez a mano para aceptar la huella del equipo. El equipo de destino también necesita `rsync`.
  2. La carpeta de destino tiene que existir (no se crea) y estar en un disco distinto del de los respaldos: así un disco externo desmontado no
     pasa por una copia hecha. Una transferencia sin avance se abandona a los 300 segundos (`COGNION_COPIA_ESPERA`).
  3. Probá con `./cognion.sh respaldar`: tiene que decir `Copia externa en: …`. `./cognion.sh estado` avisa si no hay destino configurado o si la
     última copia tiene más de 36 horas. Si la copia falla, el respaldo local queda igual y el aviso va a `respaldos/respaldar.log`.
  4. **En el destino nunca se borra nada**, así un problema del servidor no alcanza a esas copias: se acumula una por día (más las de cada
     despliegue) y el espacio lo administrás vos.
  5. **Las copias tienen datos de estudiantes y no van cifradas:** limitá el acceso a la carpeta de destino.
  6. Una vez por mes, traé una copia del destino, comprobala (`sha256sum -c cognion-<fecha>.dump.sha256`) y ensayá restaurarla (punto siguiente).
     Un respaldo que nunca se restauró no está comprobado.
- **Ensayo de restauración** (no toca la base real; recomendado una vez por mes): `./cognion.sh restaurar respaldos/cognion-<fecha>.dump`.
- **Restaurar de verdad:** `./cognion.sh restaurar respaldos/cognion-<fecha>.dump --reemplazar` (pide escribir `RESTAURAR`; detiene la aplicación,
  restaura en una sola transacción y la vuelve a levantar; se pierde lo cargado después de ese respaldo).

## 8. Abrir la aplicación por la dirección correcta

Los alumnos y los docentes deben abrir Cognión por la dirección pública (el dominio, o la IP o el nombre `.local` en el camino B). `localhost` solo
funciona en la computadora donde corre el servidor y **no sirve en los celulares de los alumnos**: compartí en clase la dirección pública.

## 9. Limitaciones conocidas de la versión 1.4

- **El camino A (servidor con Docker) no se ensayó en un servidor real.** El CI lo ejercita contra Docker real en `localhost` (con certificado interno):
  arranque, respaldo y ensayo de restauración contra PostgreSQL real, `desplegar` y `rollback`. Quedan por probar el certificado de Let's Encrypt con
  un dominio, el firewall y el comportamiento en un servidor de la facultad (Issue #624). Si ensayás este camino y algo falla, avisá: se corrige como `1.4.x`.
- **Actualizar desde la `1.2.0` o anteriores pasa los correos de las cuentas a minúsculas.** Si dos cuentas quedarían con el mismo correo (por ejemplo `Ana@x.com` y `ana@x.com`), la migración se detiene sin cambiar nada y lista las cuentas: cambiá o dá de baja una de cada par y volvé a migrar (`cognion.sh migrar`).
- **Actualizar a la `1.3.0` retira las invitaciones:** la migración borra la tabla `invitacion` y los links ya emitidos dejan de servir (quien abre uno ve un aviso para crear su cuenta). El respaldo anterior a `desplegar` la conserva; la vuelta atrás la recrea vacía (`ADR-043`).
- **Actualizar a la `1.4.0` agrega las tablas de trabajos prácticos** con cinco migraciones; no cambia los datos existentes. Deshacerlas borra los trabajos prácticos cargados: para volver atrás sin perderlos, cambiá solo la imagen.
- **Los KPIs históricos (`RF-18`)** no están implementados. Las preguntas se importan desde JSON, no desde PDF (`ADR-036`).
- **No hay respaldo automático a la nube** ni un runbook operativo completo. La copia externa del camino A va al destino que configures y no se probó contra una máquina remota real; los caminos B y C no tienen copia externa automática.
- **Los registros ocupan hasta 30 MB por servicio** (3 archivos de 10 MB, rotados). Con el uso previsto (una comisión de 60 alumnos) los de la aplicación alcanzan para unas 4 a 5 semanas; antes de ese plazo se pisan los más viejos. Si necesitás conservar más, copiá los de `docker compose logs` antes.
- **No hay despliegue automático:** el CD publica la imagen, pero el despliegue en el servidor lo ejecutás vos (`./cognion.sh desplegar`).
- **Solo x86_64** y una sola instancia de la aplicación (sin alta disponibilidad).
- **La aplicación corre con un solo proceso y no hay que cambiarlo.** No agregues `--workers` ni `WEB_CONCURRENCY` ni levantes una segunda réplica «para que ande más rápido»: el canal de la sesión en vivo guarda las conexiones en la memoria del proceso, así que con dos procesos parte de los alumnos deja de recibir los mensajes y no aparece ningún error. Un test del proyecto falla si el `Dockerfile` o un `docker-compose` piden más de un proceso. El verificador de vencimientos sí está protegido por un bloqueo de PostgreSQL: si dos procesos arrancan, solo uno corre cada vuelta.
- **UAT de la 1.4:** se verificó en una instalación local, con un navegador de escritorio en tamaño de celular, sobre una copia migrada de una base de la
  `1.3.0`. No se probó la evaluación de trabajos prácticos en un celular real ni en una clase, ni el envío real de correo.

## 10. Problemas frecuentes

| Síntoma | Qué mirar |
|---|---|
| `Falta el plugin 'docker compose'` | Instalá Docker Compose v2 (`docker-compose-plugin`). |
| Caddy no obtiene el certificado | El DNS del dominio debe apuntar al servidor y los puertos 80 y 443 deben llegar a él. `./cognion.sh logs caddy`. |
| El puerto 80 o el 443 ya está en uso | Cambiá `COGNION_HTTP_PORT`/`COGNION_HTTPS_PORT` en `.env` o liberá el puerto. |
| `/api/health/ready` responde 503 | La aplicación vive pero la base no responde: `./cognion.sh logs db`. |
| La aplicación no arranca con `ENTORNO=produccion` | Falta configurar el correo (`./cognion.sh email`), o hay valores de `localhost` en el `.env`. |
