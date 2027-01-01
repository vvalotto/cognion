import { useCallback } from "react"

import { ApiError } from "@/lib/api-client"
import { obtenerRevision } from "@/lib/revision-api"
import { obtenerTrabajo } from "@/lib/trabajos-practicos-api"
import { useConsulta } from "@/lib/use-consulta"

import { elegirEntrega, porEvaluar } from "./entregas-por-evaluar"

/** La revisión de un grupo y lo que la rodea: si todavía se puede cambiar y qué grupo sigue por evaluar. */
export function useRevision({
  trabajoId,
  comisionId,
  grupoId,
  entregaId,
}: {
  trabajoId: string
  comisionId: string
  grupoId: string
  entregaId: string
}) {
  const { datos, error, actualizar, recargar } = useConsulta(
    useCallback(
      (signal: AbortSignal) => obtenerRevision(grupoId, entregaId, signal),
      [grupoId, entregaId],
    ),
  )
  const { datos: contexto, error: errorDelContexto } = useConsulta(
    useCallback(
      async (signal: AbortSignal) => {
        const trabajo = await obtenerTrabajo(trabajoId, signal)
        const { tablero } = await elegirEntrega(trabajo, comisionId, entregaId, signal)
        const abierta = trabajo.aplicaciones.some((a) => a.comision_id === comisionId && a.abierta)
        return {
          anulada: tablero === null,
          comisionCerrada: !abierta,
          editable: abierta && tablero !== null,
          siguiente: abierta
            ? tablero?.grupos.find((grupo) => grupo.id !== grupoId && porEvaluar(grupo))
            : undefined,
        }
      },
      [trabajoId, comisionId, grupoId, entregaId],
    ),
  )
  const fallo = error ?? errorDelContexto
  return {
    revision: datos,
    actualizar,
    recargar,
    contexto,
    fallo:
      fallo === null
        ? null
        : fallo instanceof ApiError
          ? fallo.message
          : "No se pudo cargar la entrega del grupo.",
  }
}
