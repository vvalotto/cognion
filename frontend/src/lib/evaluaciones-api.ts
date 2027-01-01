import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/**
 * Cliente de la evaluación de un grupo en una entrega (`US-14.2.1`). Cada operación devuelve la evaluación de
 * quien la pide: de los demás docentes solo dice si confirmaron.
 */
export type Evaluacion = Esquema<"EvaluacionDeEntregaResponse">
export type Tablero = Esquema<"TableroResponse">
export type GrupoDelTablero = Esquema<"GrupoDelTableroResponse">
export type Valor = Esquema<"MarcarCriterioRequest">["valor"]

const ruta = (grupoId: string, entregaId: string) =>
  `/grupos/${grupoId}/entregas/${entregaId}/evaluacion`

/** Los grupos de la comisión en una entrega, con su estado para quien consulta. */
export function obtenerTablero(
  trabajoId: string,
  comisionId: string,
  entregaId: string,
  signal?: AbortSignal,
) {
  return apiFetch<Tablero>(
    `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}/entregas/${entregaId}/tablero`,
    { signal },
  )
}

export function obtenerEvaluacion(grupoId: string, entregaId: string, signal?: AbortSignal) {
  return apiFetch<Evaluacion>(ruta(grupoId, entregaId), { signal })
}

export function marcarCriterio(
  grupoId: string,
  entregaId: string,
  criterioId: string,
  valor: Valor,
  signal?: AbortSignal,
) {
  return apiFetch<Evaluacion>(`${ruta(grupoId, entregaId)}/criterios/${criterioId}`, {
    method: "PUT",
    body: { valor } satisfies Esquema<"MarcarCriterioRequest">,
    signal,
  })
}

export function anotarObservacion(
  grupoId: string,
  entregaId: string,
  texto: string,
  signal?: AbortSignal,
) {
  return apiFetch<Evaluacion>(`${ruta(grupoId, entregaId)}/observacion`, {
    method: "PUT",
    body: { texto } satisfies Esquema<"ObservacionRequest">,
    signal,
  })
}

/** Da por terminada la evaluación de quien la pide. */
export function confirmarEvaluacion(grupoId: string, entregaId: string, signal?: AbortSignal) {
  return apiFetch<Evaluacion>(`${ruta(grupoId, entregaId)}/confirmacion`, { method: "POST", signal })
}
