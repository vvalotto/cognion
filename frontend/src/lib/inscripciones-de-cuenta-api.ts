import { apiFetch } from "@/lib/api-client"
import type { ComisionesParaEstudiante } from "@/lib/identidad-estudiante-api"

/** Lo que cursa el estudiante de la cuenta, dónde se lo puede inscribir y lo que cursó (`US-13.3.2`). */
export function listarComisionesDeCuenta(
  usuarioId: string,
  signal?: AbortSignal,
): Promise<ComisionesParaEstudiante> {
  return apiFetch<ComisionesParaEstudiante>(`/cuentas/${usuarioId}/comisiones`, { signal })
}

export async function inscribirCuenta(
  usuarioId: string,
  comisionId: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch(`/cuentas/${usuarioId}/inscripciones`, {
    method: "POST",
    body: { comision_id: comisionId },
    signal,
  })
}

export async function cambiarDeComisionCuenta(
  usuarioId: string,
  comisionId: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch(`/cuentas/${usuarioId}/inscripciones/cambio`, {
    method: "POST",
    body: { comision_id: comisionId },
    signal,
  })
}
