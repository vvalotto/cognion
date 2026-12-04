#!/usr/bin/env bash
# Respalda la base de Cognión (US-10.2.2): `pg_dump -Fc` desde el contenedor, verificado, con sha256 y rotación.
#
#   ./respaldar.sh            (o ./cognion.sh respaldar)
#
# Variables opcionales:
#   COGNION_RESPALDOS     carpeta destino          (por defecto ./respaldos, junto a este script)
#   COGNION_RESPALDOS_N   últimos respaldos a conservar (por defecto 30)
#   COGNION_RESPALDOS_MESES  meses de los que además se conserva la primera copia (por defecto 12; ADR-035)
#   COGNION_COPIA_DESTINO    destino de rsync fuera del servidor: usuario@equipo:/carpeta o una carpeta montada
#                            (del entorno o de .env). En el destino nunca se borra nada.
#                            Una carpeta del mismo disco que los respaldos no cuenta (COGNION_COPIA_MISMO_DISCO=si lo permite).
#   COGNION_COPIA_ESPERA     segundos sin avance tras los que rsync abandona (por defecto 300)
#
# Si algo falla no queda ningún archivo a medias. `./cognion.sh desplegar` lo ejecuta antes de migrar y se aborta si falla.
# Configurá el destino externo: un disco roto se lleva la base y también las copias que estén en él.
# Si la copia externa falla, el respaldo local queda y el comando termina bien (no frena el despliegue).
set -euo pipefail
cd "$(dirname "$0")"

abortar() { echo "ERROR: $1" >&2; [ -n "${2:-}" ] && echo "  → $2" >&2; exit 1; }
hash_sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }

command -v docker >/dev/null 2>&1 || abortar "Falta docker."
[ -f .env ] || abortar "No existe deploy/servidor/.env." "Ejecutá ./preparar-env.sh primero."
DESTINO="${COGNION_RESPALDOS:-./respaldos}"
CONSERVAR="${COGNION_RESPALDOS_N:-30}"
MESES="${COGNION_RESPALDOS_MESES:-12}"
case "$CONSERVAR" in ''|*[!0-9]*|0) abortar "COGNION_RESPALDOS_N debe ser un entero positivo (recibí '$CONSERVAR')." ;; esac
case "$MESES" in ''|*[!0-9]*) abortar "COGNION_RESPALDOS_MESES debe ser un entero, cero o más (recibí '$MESES')." ;; esac
EXTERNO="${COGNION_COPIA_DESTINO-$(grep -E '^COGNION_COPIA_DESTINO=' .env | head -n 1 | cut -d= -f2- || true)}"

umask 077
mkdir -p "$DESTINO"
ARCHIVO="$DESTINO/cognion-$(date +%Y%m%d-%H%M%S).dump"
PARCIAL="$ARCHIVO.parcial"
trap 'rm -f "$PARCIAL" "$PARCIAL.err"' EXIT

if ! docker compose exec -T db pg_dump -Fc -U cognion cognion > "$PARCIAL" 2> "$PARCIAL.err"; then
  cat "$PARCIAL.err" >&2
  abortar "pg_dump falló." "¿Está la base arriba? Probá: ./cognion.sh iniciar"
fi
# Verificación: no vacío y legible por pg_restore.
if [ ! -s "$PARCIAL" ] || ! docker compose exec -T db pg_restore --list < "$PARCIAL" >/dev/null 2>&1; then
  abortar "El respaldo generado está vacío o no es legible; se descartó."
fi
mv "$PARCIAL" "$ARCHIVO"
( cd "$DESTINO" && hash_sha256 "$(basename "$ARCHIVO")" > "$(basename "$ARCHIVO").sha256" )

# Rotación: el nombre lleva fecha y hora, así que ordenar por nombre es ordenar por antigüedad. Se conservan los
# últimos N y la primera copia de cada uno de los últimos MESES meses que tengan copias.
SOBRAN="$(ls -1 "$DESTINO"/cognion-*.dump | sort | awk -v n="$CONSERVAR" -v meses="$MESES" '
  { a[NR] = $0; nombre = $0; sub(/.*\//, "", nombre); mes[NR] = substr(nombre, 9, 6)
    if (!(mes[NR] in primera)) { primera[mes[NR]] = NR; orden[++total] = mes[NR] } }
  END {
    for (m = total; m > 0 && m > total - meses; m--) guardar[primera[orden[m]]] = 1
    for (i = 1; i <= NR - n; i++) if (!(i in guardar)) print a[i]
  }')"
for viejo in $SOBRAN; do rm -f "$viejo" "$viejo.sha256"; done

echo "Respaldo listo: $ARCHIVO ($(du -h "$ARCHIVO" | cut -f1))"
echo "Conservados: $(ls -1 "$DESTINO"/cognion-*.dump | wc -l | tr -d ' ') (últimos $CONSERVAR y uno por mes durante $MESES meses)"

# Número del dispositivo donde está una carpeta (GNU stat y, si no, BSD).
disco_de() { stat -c %d "$1" 2>/dev/null || stat -f %d "$1"; }
# Copia fuera del servidor (ADR-035). Sin --delete: un problema acá no puede borrar las copias de afuera.
copiar_afuera() {
  command -v rsync >/dev/null 2>&1 || { echo "  Falta rsync en el servidor." >&2; return 1; }
  case "$EXTERNO" in
    *:*) ;;
    *)
      [ -d "$EXTERNO" ] || { echo "  La carpeta $EXTERNO no existe (¿el disco está montado?)." >&2; return 1; }
      # Un disco desmontado deja su punto de montaje como una carpeta común del disco local.
      if [ "${COGNION_COPIA_MISMO_DISCO:-}" != "si" ] && [ "$(disco_de "$EXTERNO")" = "$(disco_de "$DESTINO")" ]; then
        echo "  $EXTERNO está en el mismo disco que los respaldos (¿el disco externo está montado?)." >&2
        return 1
      fi
      ;;
  esac
  local destino="$EXTERNO"
  case "$destino" in *:|*/) ;; *) destino="$destino/" ;; esac
  # Sin preguntas por terminal: desde el cron una contraseña dejaría la copia colgada.
  # Van todos los que haya: rsync saltea los que ya están y así se recuperan los días en que la copia falló.
  # --timeout corta una transferencia colgada, que si no frenaría el despliegue.
  RSYNC_RSH="${RSYNC_RSH:-ssh -o BatchMode=yes -o ConnectTimeout=30}" \
    rsync -t --timeout="${COGNION_COPIA_ESPERA:-300}" "$DESTINO"/cognion-*.dump "$DESTINO"/cognion-*.dump.sha256 "$destino"
}
if [ -n "$EXTERNO" ]; then
  if copiar_afuera; then
    basename "$ARCHIVO" > "$DESTINO/ultima-copia-externa"
    echo "Copia externa en: $EXTERNO"
  else
    echo "AVISO: la copia externa falló ($EXTERNO). El respaldo local quedó en $ARCHIVO." >&2
  fi
fi
