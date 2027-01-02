import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/**
 * Cliente de los grupos de un trabajo práctico (`US-14.1.2`). Todas las operaciones son de un docente de la
 * comisión y devuelven todos sus grupos.
 */
export type Grupos = Esquema<"GruposResponse">
export type Grupo = Esquema<"GrupoResponse">
export type Persona = Esquema<"PersonaResponse">

const rutaDeComision = (trabajoId: string, comisionId: string) =>
  `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}/grupos`

export function obtenerGrupos(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiFetch<Grupos>(rutaDeComision(trabajoId, comisionId), { signal })
}

/** Arma un grupo con estudiantes que no tienen; queda último en la lista. */
export function armarGrupo(
  trabajoId: string,
  comisionId: string,
  estudiantesIds: string[],
  signal?: AbortSignal,
) {
  return apiFetch<Grupos>(rutaDeComision(trabajoId, comisionId), {
    method: "POST",
    body: { estudiantes_ids: estudiantesIds } satisfies Esquema<"EstudiantesRequest">,
    signal,
  })
}

export function sumarEstudiantes(grupoId: string, estudiantesIds: string[], signal?: AbortSignal) {
  return apiFetch<Grupos>(`/grupos/${grupoId}/integrantes`, {
    method: "POST",
    body: { estudiantes_ids: estudiantesIds } satisfies Esquema<"EstudiantesRequest">,
    signal,
  })
}

export function cambiarDeGrupo(
  grupoId: string,
  estudianteId: string,
  destinoId: string,
  signal?: AbortSignal,
) {
  return apiFetch<Grupos>(`/grupos/${grupoId}/cambios-de-grupo`, {
    method: "POST",
    body: {
      estudiante_id: estudianteId,
      grupo_destino_id: destinoId,
    } satisfies Esquema<"CambioDeGrupoRequest">,
    signal,
  })
}

/** Reemplaza a los docentes del grupo o, con `entregaId`, solo los de esa entrega. */
export function asignarDocentes(
  grupoId: string,
  docentesIds: string[],
  entregaId: string | null,
  signal?: AbortSignal,
) {
  const grupo = `/grupos/${grupoId}`
  return apiFetch<Grupos>(`${entregaId ? `${grupo}/entregas/${entregaId}` : grupo}/docentes`, {
    method: "PUT",
    body: { docentes_ids: docentesIds } satisfies Esquema<"DocentesRequest">,
    signal,
  })
}

/** La entrega vuelve a los docentes del grupo. */
export function quitarCambioDeDocentes(grupoId: string, entregaId: string, signal?: AbortSignal) {
  return apiFetch<Grupos>(`/grupos/${grupoId}/entregas/${entregaId}/docentes`, {
    method: "DELETE",
    signal,
  })
}
