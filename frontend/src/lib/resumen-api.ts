import { apiDescargar, apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/** Cliente del resumen de la comisión: todas las notas, su PDF y lo que falta cerrar (`US-14.3.2`). */
export type Resumen = Esquema<"ResumenResponse">
export type GrupoDelResumen = Esquema<"GrupoDelResumenResponse">
export type EstudianteDelResumen = Esquema<"EstudianteDelResumenResponse">
export type Pendiente = Esquema<"PendienteResponse">

const ruta = (trabajoId: string, comisionId: string) =>
  `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}/resumen`

export function obtenerResumen(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiFetch<Resumen>(ruta(trabajoId, comisionId), { signal })
}

export function descargarResumen(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiDescargar(`${ruta(trabajoId, comisionId)}.pdf`, { signal })
}

/** Cuántos grupos quedan sin cerrar por entrega y en la nota final; vacío si no falta nada. */
export function listarPendientes(comisionId: string, signal?: AbortSignal) {
  return apiFetch<Pendiente[]>(`/trabajos-practicos/comisiones/${comisionId}/pendientes`, { signal })
}
