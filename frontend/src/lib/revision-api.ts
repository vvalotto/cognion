import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/**
 * Cliente para revisar, cerrar y reabrir la entrega de un grupo (`US-14.2.2`). `notas` es nulo mientras quien
 * consulta no las puede ver. Las notas llegan calculadas, como texto con dos decimales («7.75»).
 */
export type Revision = Esquema<"RevisionResponse">
export type NotasDeEntrega = Esquema<"NotasDeEntregaResponse">
export type CambioDeEvaluacion = Esquema<"CambioDeEvaluacionResponse">
export type Nota = Esquema<"NotaResponse">

const ruta = (grupoId: string, entregaId: string, que: string) =>
  `/grupos/${grupoId}/entregas/${entregaId}/${que}`

export function obtenerRevision(grupoId: string, entregaId: string, signal?: AbortSignal) {
  return apiFetch<Revision>(ruta(grupoId, entregaId, "revision"), { signal })
}

/** Cierra con la nota que se vio; si otro docente la cambió en el medio, el servidor lo rechaza. */
export function cerrarEntrega(
  grupoId: string,
  entregaId: string,
  nota: string,
  signal?: AbortSignal,
) {
  return apiFetch<Revision>(ruta(grupoId, entregaId, "cierre"), {
    method: "POST",
    body: { nota } satisfies Esquema<"CerrarEntregaRequest">,
    signal,
  })
}

export function reabrirEntrega(grupoId: string, entregaId: string, signal?: AbortSignal) {
  return apiFetch<Revision>(ruta(grupoId, entregaId, "reapertura"), { method: "POST", signal })
}
