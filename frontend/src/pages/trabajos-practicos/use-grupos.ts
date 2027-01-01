import { useCallback } from "react"

import { obtenerGrupos } from "@/lib/grupos-api"
import { obtenerTrabajo } from "@/lib/trabajos-practicos-api"
import { useConsulta } from "@/lib/use-consulta"

/** El trabajo y los grupos de la comisión; `actualizar` los reemplaza con lo que devuelve una operación. */
export function useGrupos(trabajoId?: string, comisionId?: string) {
  const { datos: trabajo, error: errorDelTrabajo } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (trabajoId ? obtenerTrabajo(trabajoId, signal) : null),
      [trabajoId],
    ),
  )
  const { datos: grupos, error: errorDeGrupos, actualizar } = useConsulta(
    useCallback(
      (signal: AbortSignal) =>
        trabajoId && comisionId ? obtenerGrupos(trabajoId, comisionId, signal) : null,
      [trabajoId, comisionId],
    ),
  )
  const aplicacion = trabajo?.aplicaciones.find((a) => a.comision_id === comisionId)
  return {
    trabajo,
    grupos,
    actualizar,
    abierta: aplicacion?.abierta ?? false,
    anuladas: aplicacion?.entregas_anuladas ?? [],
    fallo: errorDelTrabajo !== null || errorDeGrupos !== null,
  }
}
