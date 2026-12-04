#!/usr/bin/env bash
# Operación del servidor Linux con Docker (US-10.2.2). Se ejecuta desde cualquier carpeta.
#
#   cognion.sh iniciar         levanta la base, aplica las migraciones y arranca la aplicación y el proxy
#   cognion.sh migrar          aplica las migraciones (paso explícito; la aplicación nunca migra al arrancar, US-8.1.4)
#   cognion.sh administrador   crea el primer Administrador (nombre y email por ADMIN_NOMBRE/ADMIN_EMAIL o se piden;
#                              la contraseña se pide por terminal sin eco, o ADMIN_PASSWORD en una corrida no interactiva)
#   cognion.sh email           activa el envío real de emails por SMTP (pide usuario y contraseña de aplicación por
#                              terminal sin eco, comprueba que el puerto 587 salga desde este servidor y reinicia la aplicación)
#   cognion.sh email probar <destino>  envía un email de prueba con el código de la imagen desplegada
#   cognion.sh email consola   vuelve a dejar los emails en el log (sin SMTP)
#   cognion.sh estado          muestra los servicios, las versiones y consulta /api/health y /api/health/ready
#   cognion.sh desplegar <imagen>  baja la imagen, respalda si puede, migra con la imagen nueva (la vieja sigue sirviendo),
#                              la reemplaza y espera la salud; si no responde vuelve sola a la anterior (US-8.6.4)
#   cognion.sh rollback        vuelve a la versión anterior (solo de imagen: las migraciones no se deshacen)
#   cognion.sh respaldar       copia verificada de la base (pg_dump) en ./respaldos, con rotación y copia externa (ver respaldar.sh)
#   cognion.sh programar-respaldo  deja el respaldo diario en el cron del usuario (idempotente; `iniciar` y `desplegar` lo hacen solos)
#   cognion.sh restaurar <archivo> [--reemplazar]  ensayo de restauración, o reemplazo de la base (ver restaurar.sh)
#   cognion.sh logs [servicio] sigue el log
#   cognion.sh detener         baja los servicios (los datos quedan en el volumen)
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=salud.sh
source ./salud.sh

abortar() { echo "ERROR: $1" >&2; [ -n "${2:-}" ] && echo "  → $2" >&2; exit 1; }
command -v docker >/dev/null 2>&1 || abortar "Falta docker." "Instalá Docker Engine y el plugin compose."
docker compose version >/dev/null 2>&1 || abortar "Falta el plugin 'docker compose'." "Instalá docker-compose-plugin (Docker Compose v2)."
[ -f .env ] || abortar "No existe deploy/servidor/.env." "Ejecutá deploy/servidor/preparar-env.sh <dominio> primero (o --sin-dominio <ip>)."
compose() { docker compose "$@"; }
# Con terminal interactiva `run` reserva un tty; sin ella (CI) hay que pasarle -T.
correr() { if [ -t 0 ]; then compose run --rm "$@"; else compose run --rm -T "$@"; fi; }
dominio() { grep -E '^COGNION_DOMINIO=' .env | cut -d= -f2-; }
leer_env() { grep -E "^$1=" .env | head -n 1 | cut -d= -f2- || true; }
# Dirección base para consultar la salud: con dominio es https; sin dominio (COGNION_DOMINIO=:80) es http en esta máquina.
url_base() {
  local d p; d="$(dominio)"
  if [ "${d#:}" != "$d" ]; then
    p="$(leer_env COGNION_HTTP_PORT)"; echo "http://localhost:${p:-80}"
  else
    p="$(leer_env COGNION_HTTPS_PORT)"
    if [ -n "$p" ] && [ "$p" != "443" ]; then echo "https://${d}:${p}"; else echo "https://${d}"; fi
  fi
}
# Reemplaza o agrega una clave de .env de forma atómica y conservando los permisos 600.
escribir_env() {
  local tmp; tmp="$(mktemp ./.env.XXXXXX)"; chmod 600 "$tmp"
  { grep -v -E "^$1=" .env || true; } > "$tmp"
  printf '%s=%s\n' "$1" "$2" >> "$tmp"
  mv "$tmp" .env
}
# Respaldo programado (DO-02). Una sola línea en el cron del usuario, marcada para poder reemplazarla sin duplicarla.
MARCA_CRON="# cognion-respaldo"
carpeta_respaldos() { echo "${COGNION_RESPALDOS:-./respaldos}"; }
respaldo_programado() { command -v crontab >/dev/null 2>&1 && crontab -l 2>/dev/null | grep -q -F "$MARCA_CRON"; }
programar_respaldo() {
  command -v crontab >/dev/null 2>&1 || { echo "AVISO: no hay 'crontab' en este servidor; programá ./respaldar.sh con tu planificador." >&2; return 1; }
  local destino linea resto
  destino="$(carpeta_respaldos)"; (umask 077; mkdir -p "$destino")
  linea="${COGNION_RESPALDO_HORARIO:-0 3 * * *} cd $(pwd) && ${COGNION_RESPALDOS:+COGNION_RESPALDOS=$COGNION_RESPALDOS }./respaldar.sh >> ${destino}/respaldar.log 2>&1 ${MARCA_CRON}"
  resto="$(crontab -l 2>/dev/null | grep -v -F "$MARCA_CRON" || true)"
  { [ -n "$resto" ] && printf '%s\n' "$resto"; printf '%s\n' "$linea"; } | crontab - || return 1
  echo "Respaldo programado: ${COGNION_RESPALDO_HORARIO:-0 3 * * *} (cron del usuario $(id -un))."
}
# Edad del último respaldo y si el cron está puesto: la copia que nadie mira no sirve (DO-02).
mostrar_respaldos() {
  local destino ultimo ahora hechos horas maximo="${COGNION_RESPALDO_MAX_HORAS:-36}"
  destino="$(carpeta_respaldos)"
  ultimo="$(ls -1 "$destino"/cognion-*.dump 2>/dev/null | sort | tail -n 1 || true)"
  if [ -z "$ultimo" ]; then
    echo "AVISO: no hay respaldos en ${destino}. Ejecutá: ./cognion.sh respaldar"
  else
    ahora="$(date +%s)"; hechos="$(stat -c %Y "$ultimo" 2>/dev/null || stat -f %m "$ultimo")"
    horas=$(( (ahora - hechos) / 3600 ))
    echo "Último respaldo:  $(basename "$ultimo") (hace ${horas} h)"
    if [ "$horas" -gt "$maximo" ]; then
      echo "AVISO: el último respaldo tiene más de ${maximo} h. Revisá ${destino}/respaldar.log y el cron (crontab -l)."
    fi
  fi
  if respaldo_programado; then echo "Respaldo diario:  programado en el cron"; else echo "AVISO: el respaldo diario no está programado. Ejecutá: ./cognion.sh programar-respaldo"; fi
}
# La copia fuera del servidor (ADR-035): sin ella, un disco roto se lleva la base y los respaldos.
mostrar_copia_externa() {
  local destino marca horas maximo="${COGNION_RESPALDO_MAX_HORAS:-36}"
  destino="${COGNION_COPIA_DESTINO-$(leer_env COGNION_COPIA_DESTINO)}"
  if [ -z "$destino" ]; then
    echo "AVISO: no hay destino para la copia externa. Definí COGNION_COPIA_DESTINO en .env."
    return 0
  fi
  marca="$(carpeta_respaldos)/ultima-copia-externa"
  if [ ! -f "$marca" ]; then
    echo "AVISO: todavía no se hizo ninguna copia externa a ${destino}. Probá: ./cognion.sh respaldar"
    return 0
  fi
  horas=$(( ($(date +%s) - $(stat -c %Y "$marca" 2>/dev/null || stat -f %m "$marca")) / 3600 ))
  echo "Copia externa:    hace ${horas} h (${destino})"
  if [ "$horas" -gt "$maximo" ]; then
    echo "AVISO: la última copia externa tiene más de ${maximo} h. Revisá $(carpeta_respaldos)/respaldar.log y el destino."
  fi
}
# Aplica las migraciones con la imagen que reciba (por defecto la de .env). Después de un rollback la base conoce una
# migración que la imagen vieja no trae y alembic falla aunque no haya nada que aplicar: ahí se sigue sin migrar, para
# que el servidor no quede caído (las migraciones no se deshacen).
migrar_base() {
  local salida
  if salida="$(COGNION_IMAGE="${1:-$(leer_env COGNION_IMAGE)}" compose run --rm -T app alembic upgrade head 2>&1)"; then
    printf '%s\n' "$salida"
    return 0
  fi
  printf '%s\n' "$salida" >&2
  case "$salida" in
    *"Can't locate revision identified by"*)
      echo "AVISO: la base tiene migraciones más nuevas que esta versión (pasa después de un rollback). Se sigue sin migrar." >&2
      return 0
      ;;
  esac
  return 1
}
# Levanta la aplicación con la imagen que dice .env y espera a que su healthcheck (/api/health) responda.
levantar_app() { compose up -d --wait --wait-timeout "${COGNION_ESPERA_SALUD:-90}" app; }

case "${1:-}" in
  iniciar)
    compose up -d --wait db
    migrar_base || abortar "La migración falló." "No se cambió la aplicación. Revisá el mensaje de arriba."
    compose up -d --wait app
    compose up -d caddy
    echo "Servicios arriba. Probá: $(url_base)/api/health"
    programar_respaldo || true
    ;;
  migrar)
    compose up -d --wait db
    migrar_base || abortar "La migración falló." "No se cambió la aplicación. Revisá el mensaje de arriba."
    ;;
  administrador)
    compose up -d --wait db
    if [ -z "${ADMIN_NOMBRE:-}" ]; then read -r -p "Nombre y apellido del Administrador: " ADMIN_NOMBRE; fi
    if [ -z "${ADMIN_EMAIL:-}" ]; then read -r -p "Email del Administrador: " ADMIN_EMAIL; fi
    export ADMIN_NOMBRE ADMIN_EMAIL
    correr -e ADMIN_NOMBRE -e ADMIN_EMAIL ${ADMIN_PASSWORD:+-e ADMIN_PASSWORD} app \
      python -m src.identidad.frameworks.cli.bootstrap_administrador
    ;;
  email)
    case "${2:-}" in
      consola)
        escribir_env EMAIL_MODO consola
        levantar_app
        echo "Emails en modo consola: quedan en el log (cognion.sh logs app)."
        ;;
      probar)
        [ -n "${3:-}" ] || abortar "Falta el destinatario." "Uso: cognion.sh email probar <destino>"
        [ "$(leer_env EMAIL_MODO)" = "smtp" ] || abortar "EMAIL_MODO no es smtp." "Ejecutá primero: cognion.sh email"
        correr -e DESTINO="$3" app python -c "
import asyncio, os
from src.shared.frameworks.smtp import enviar_email
asyncio.run(enviar_email(None, os.environ['DESTINO'], 'Cognión — prueba de envío', 'Email de prueba desde el servidor.'))
print('Enviado a', os.environ['DESTINO'])
" || abortar "El envío falló." "Revisá usuario/contraseña de aplicación con: cognion.sh email"
        ;;
      "")
        HOST_SMTP="${SMTP_HOST:-smtp.gmail.com}"; PUERTO_SMTP="${SMTP_PORT:-587}"
        echo "Comprobando que ${HOST_SMTP}:${PUERTO_SMTP} salga desde este servidor..."
        if ! timeout 10 bash -c "exec 3<>/dev/tcp/${HOST_SMTP}/${PUERTO_SMTP}" 2>/dev/null; then
          abortar "No se puede salir a ${HOST_SMTP}:${PUERTO_SMTP}." "Revisá el firewall del servidor o de la red, o probá otro puerto de envío (algunos proveedores bloquean el 25)."
        fi
        echo "ok"
        read -r -p "Cuenta de Gmail (usuario y remitente): " USUARIO_SMTP
        read -r -s -p "Contraseña de aplicación (16 letras, no se muestra): " PASSWORD_SMTP; echo
        PASSWORD_SMTP="${PASSWORD_SMTP// /}"
        [ -n "$USUARIO_SMTP" ] && [ -n "$PASSWORD_SMTP" ] || abortar "Usuario o contraseña vacíos."
        escribir_env SMTP_HOST "$HOST_SMTP"
        escribir_env SMTP_PORT "$PUERTO_SMTP"
        escribir_env SMTP_USER "$USUARIO_SMTP"
        escribir_env SMTP_PASSWORD "$PASSWORD_SMTP"
        escribir_env SMTP_FROM "$USUARIO_SMTP"
        escribir_env EMAIL_MODO smtp
        unset PASSWORD_SMTP
        levantar_app
        echo "Emails por SMTP activados. Probá: cognion.sh email probar <tu_correo>"
        ;;
      *) abortar "Subcomando desconocido: ${2}" "Usos: email | email probar <destino> | email consola" ;;
    esac
    ;;
  estado)
    compose ps
    echo "Versión actual:   $(leer_env COGNION_IMAGE)"
    echo "Versión anterior: $(leer_env COGNION_IMAGE_ANTERIOR)"
    mostrar_salud "$(url_base)"
    mostrar_respaldos
    mostrar_copia_externa
    ;;
  desplegar)
    imagen="${2:-}"
    [ -n "$imagen" ] || abortar "Indicá la imagen a desplegar." "Ej.: $0 desplegar ghcr.io/vvalotto/cognion:v0.8.2"
    actual="$(leer_env COGNION_IMAGE)"
    anterior_previo="$(leer_env COGNION_IMAGE_ANTERIOR)"
    [ -n "$actual" ] || abortar "No encuentro COGNION_IMAGE en .env." "Revisá deploy/servidor/.env."
    echo "• Desplegando $imagen (versión actual: $actual)"

    # 1. Bajar la imagen. Si falla no se toca nada. Una imagen cargada a mano (docker load) no se baja.
    if ! docker image inspect "$imagen" >/dev/null 2>&1; then
      docker pull "$imagen" || abortar "No pude bajar la imagen $imagen." "No se modificó nada: la versión actual sigue sirviendo."
    fi

    # 2. Respaldo previo (US-10.2.2): si falla, no se toca nada.
    ./respaldar.sh || abortar "El respaldo previo falló." "Se abortó el despliegue: la versión actual sigue sirviendo."

    # 3. Migraciones con la imagen NUEVA, mientras la aplicación vieja sigue sirviendo. Si fallan, se aborta.
    compose up -d --wait db
    if ! migrar_base "$imagen"; then
      abortar "La migración falló: el despliegue se abortó." "La versión anterior ($actual) sigue sirviendo."
    fi

    # 4. Reemplazar la aplicación y esperar la salud.
    escribir_env COGNION_IMAGE_ANTERIOR "$actual"
    escribir_env COGNION_IMAGE "$imagen"
    if levantar_app; then
      echo "Desplegado: $imagen. Versión anterior guardada para rollback: $actual"
      programar_respaldo || true
      exit 0
    fi

    # 5. La versión nueva no pasó la verificación: volver a la anterior.
    echo "ERROR: la versión nueva no respondió en /api/health. Volviendo a $actual" >&2
    escribir_env COGNION_IMAGE "$actual"
    if [ -n "$anterior_previo" ]; then escribir_env COGNION_IMAGE_ANTERIOR "$anterior_previo"; else escribir_env COGNION_IMAGE_ANTERIOR ""; fi
    if levantar_app; then
      echo "Rollback hecho: sirve $actual otra vez." >&2
    else
      echo "ATENCIÓN: tampoco la versión anterior respondió. Revisá: $0 logs app" >&2
    fi
    exit 1
    ;;
  rollback)
    anterior="$(leer_env COGNION_IMAGE_ANTERIOR)"
    actual="$(leer_env COGNION_IMAGE)"
    [ -n "$anterior" ] || abortar "No hay una versión anterior guardada." "Se guarda al desplegar con: $0 desplegar <imagen>"
    echo "• Volviendo de $actual a $anterior (solo la imagen: las migraciones aplicadas no se deshacen)"
    escribir_env COGNION_IMAGE "$anterior"
    escribir_env COGNION_IMAGE_ANTERIOR "$actual"
    levantar_app || abortar "La versión $anterior no respondió en /api/health." "Revisá: $0 logs app"
    echo "Rollback hecho: sirve $anterior."
    ;;
  respaldar)
    exec ./respaldar.sh "${@:2}"
    ;;
  programar-respaldo)
    programar_respaldo || abortar "No se pudo programar el respaldo." "Programá ./respaldar.sh con el planificador del servidor."
    ;;
  restaurar)
    exec ./restaurar.sh "${@:2}"
    ;;
  logs)
    compose logs -f --tail=100 "${@:2}"
    ;;
  detener)
    compose down
    ;;
  *)
    sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
    ;;
esac
