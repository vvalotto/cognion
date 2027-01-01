import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"
import type { Valor } from "@/lib/evaluaciones-api"

/**
 * Cliente de la entrega final de un grupo: el material, los orales y la nota final (`US-14.3.1`). Cada cambio
 * devuelve la evaluación entera, ya calculada y sin lo que quien consulta todavía no puede ver.
 */
export type Final = Esquema<"FinalResponse">
export type FinalDeEstudiante = Esquema<"FinalDeEstudianteResponse">
export type CambioFinal = Esquema<"CambioFinalResponse">
export type CalculoFinal = Esquema<"CalculoFinalResponse">
export type GrupoDelTableroFinal = Esquema<"GrupoDelTableroFinalResponse">

const ruta = (grupoId: string, que = "") => `/grupos/${grupoId}/final${que}`

export function obtenerTableroFinal(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiFetch<GrupoDelTableroFinal[]>(
    `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}/final/tablero`,
    { signal },
  )
}

export function obtenerFinal(grupoId: string, signal?: AbortSignal) {
  return apiFetch<Final>(ruta(grupoId), { signal })
}

export function evaluarMaterial(grupoId: string, valor: Valor, signal?: AbortSignal) {
  return apiFetch<Final>(ruta(grupoId, "/material"), {
    method: "PUT",
    body: { valor } satisfies Esquema<"MaterialRequest">,
    signal,
  })
}

export function ponerOral(grupoId: string, estudianteId: string, nota: number, signal?: AbortSignal) {
  return apiFetch<Final>(ruta(grupoId, `/orales/${estudianteId}`), {
    method: "PUT",
    body: { nota } satisfies Esquema<"OralRequest">,
    signal,
  })
}

export function marcarAusencia(
  grupoId: string,
  estudianteId: string,
  ausente: boolean,
  signal?: AbortSignal,
) {
  return apiFetch<Final>(ruta(grupoId, `/ausencias/${estudianteId}`), {
    method: ausente ? "PUT" : "DELETE",
    signal,
  })
}

/** Cierra con las notas que se vieron, por estudiante; si alguna cambió, el servidor lo rechaza. */
export function cerrarFinal(grupoId: string, notas: Record<string, number>, signal?: AbortSignal) {
  return apiFetch<Final>(ruta(grupoId, "/cierre"), {
    method: "POST",
    body: { notas } satisfies Esquema<"CerrarFinalRequest">,
    signal,
  })
}

export function reabrirFinal(grupoId: string, signal?: AbortSignal) {
  return apiFetch<Final>(ruta(grupoId, "/reapertura"), { method: "POST", signal })
}
