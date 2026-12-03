import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

export interface UsuarioAutoregistradoResponse {
  id: string
  nombre: string
  email: string
}

type UsuarioAutoregistradoApiResponse = Esquema<"AutoregistroResponse">

function mapearUsuarioAutoregistrado(
  response: UsuarioAutoregistradoApiResponse,
): UsuarioAutoregistradoResponse {
  return { id: response.id, nombre: response.nombre, email: response.email }
}

/** Autoregistra una cuenta de Docente, activa de inmediato (`US-ADJ-41`). Sin JWT. */
export async function autoregistrarDocente(
  nombre: string,
  email: string,
  password: string,
  signal?: AbortSignal,
): Promise<UsuarioAutoregistradoResponse> {
  const response = await apiFetch<UsuarioAutoregistradoApiResponse>(
    "/identidad/autoregistro/docente",
    { method: "POST", body: { nombre, email, password } satisfies Esquema<"AutoregistrarDocenteRequest">, signal },
  )
  return mapearUsuarioAutoregistrado(response)
}

/**
 * Autoregistra una cuenta de Estudiante asignada a una comisión, activa de inmediato
 * (`US-ADJ-42`). Sin JWT.
 */
export async function autoregistrarEstudiante(
  nombre: string,
  email: string,
  password: string,
  comisionId: string,
  signal?: AbortSignal,
): Promise<UsuarioAutoregistradoResponse> {
  const response = await apiFetch<UsuarioAutoregistradoApiResponse>(
    "/identidad/autoregistro/estudiante",
    { method: "POST", body: { nombre, email, password, comision_id: comisionId } satisfies Esquema<"AutoregistrarEstudianteRequest">, signal },
  )
  return mapearUsuarioAutoregistrado(response)
}

export type MateriaAutoregistroResponse = Esquema<"MateriaAutoregistroResponse">

/**
 * Lista las materias para el selector de la pantalla de autoregistro de Estudiante
 * (`US-ADJ-43`). Endpoint público — quien se autoregistra todavía no tiene JWT, no puede usar
 * `listarMaterias()` de `banco-preguntas-api.ts` (protegido por rol).
 */
export async function listarMateriasAutoregistro(
  signal?: AbortSignal,
): Promise<MateriaAutoregistroResponse[]> {
  return apiFetch<MateriaAutoregistroResponse[]>("/identidad/autoregistro/materias", { signal })
}

export type ComisionAutoregistroResponse = Esquema<"ComisionAutoregistroResponse">

/**
 * Lista las comisiones activas de una materia para el mismo selector (`US-ADJ-43`). Endpoint
 * público — mismo motivo que `listarMateriasAutoregistro`.
 */
export async function listarComisionesAutoregistro(
  materiaId: string,
  signal?: AbortSignal,
): Promise<ComisionAutoregistroResponse[]> {
  return apiFetch<ComisionAutoregistroResponse[]>(
    `/identidad/autoregistro/materias/${materiaId}/comisiones`,
    { signal },
  )
}
