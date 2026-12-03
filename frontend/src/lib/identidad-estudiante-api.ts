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
