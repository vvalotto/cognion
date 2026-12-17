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
export type CursadaAnterior = Esquema<"CursadaAnteriorResponse">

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

/** Da de baja al Estudiante autenticado en una comisión abierta que cursa (`US-13.2.3`). */
export async function dejarLaMateria(comisionId: string): Promise<void> {
  await apiFetch(`/identidad/estudiante/inscripciones/${comisionId}`, { method: "DELETE" })
}

/** Pasa al Estudiante autenticado a otra comisión de una materia que cursa (`US-13.2.3`). */
export async function cambiarDeComision(comisionId: string): Promise<void> {
  await apiFetch("/identidad/estudiante/inscripciones/cambio", {
    method: "POST",
    body: { comision_id: comisionId },
  })
}
