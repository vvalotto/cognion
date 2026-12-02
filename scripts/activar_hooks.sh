#!/usr/bin/env bash
# Activa los hooks del repositorio en este clon (PR-04): git no permite que un clon lo haga solo.
# Si no hay ninguna ruta de hooks configurada, apunta core.hooksPath a .githooks; si hay otra, no la toca.
# Lo llama scripts/calidad.sh. Trabaja sobre el repositorio de la carpeta actual.
set -euo pipefail
ruta="$(git config --get core.hooksPath || true)"
if [ -z "$ruta" ]; then
  git config core.hooksPath .githooks
  echo "Activé los hooks de este clon (core.hooksPath = .githooks)."
elif [ "${ruta##*/}" != ".githooks" ]; then  # sirve la ruta relativa o la absoluta
  echo "AVISO: core.hooksPath apunta a '$ruta': el hook de push del repositorio no está activo."
  echo "       Para activarlo: git config core.hooksPath .githooks"
fi
