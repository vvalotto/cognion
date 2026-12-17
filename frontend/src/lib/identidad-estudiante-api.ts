import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

export interface MateriaEstudianteResponse {
  id: string
  nombre: string
}

type MateriaEstudianteApiResponse = Esquema<"MateriaEstudianteResponse">

/** Cliente API de autoservicio del Estudiante en BC Identidad (`US-3.4.5`). */
export async function listarMisMaterias(
  signal?: AbortSignal,
): Promise<MateriaEstudianteResponse[]> {
  const response = await apiFetch<MateriaEstudianteApiResponse[]>(
    "/identidad/estudiante/materias",
    { signal },
  )
  return response.map((materia) => ({ id: materia.id, nombre: materia.nombre }))
}

export type ComisionParaEstudiante = Esquema<"ComisionParaEstudianteResponse">
export type ComisionesParaEstudiante = Esquema<"ComisionesParaEstudianteResponse">

/** Lo que cursa el Estudiante y las comisiones abiertas en las que se puede anotar (`US-13.2.2`). */
export function listarComisionesDelEstudiante(
  signal?: AbortSignal,
): Promise<ComisionesParaEstudiante> {
  return apiFetch<ComisionesParaEstudiante>("/identidad/estudiante/comisiones", { signal })
}

/** Anota al Estudiante autenticado en una comisión abierta (`US-13.2.2`). */
export async function anotarse(comisionId: string): Promise<void> {
  await apiFetch("/identidad/estudiante/inscripciones", {
    method: "POST",
    body: { comision_id: comisionId },
  })
}
