import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/** Cliente de los trabajos prácticos del estudiante: solo lo suyo y lo cerrado (`US-14.3.3`). */
export type MiTrabajoEnLista = Esquema<"MiTrabajoEnListaResponse">
export type MiTrabajo = Esquema<"MiTrabajoResponse">
export type MiEntrega = Esquema<"MiEntregaResponse">

export function listarMisTrabajos(signal?: AbortSignal) {
  return apiFetch<MiTrabajoEnLista[]>("/mis-trabajos-practicos", { signal })
}

export function obtenerMiTrabajo(trabajoId: string, signal?: AbortSignal) {
  return apiFetch<MiTrabajo>(`/mis-trabajos-practicos/${trabajoId}`, { signal })
}
