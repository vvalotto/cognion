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
 * Autoregistra una cuenta de Estudiante, activa de inmediato y sin inscripciones (`US-13.2.1`).
 * Sin JWT.
 */
export async function autoregistrarEstudiante(
  nombre: string,
  email: string,
  password: string,
  signal?: AbortSignal,
): Promise<UsuarioAutoregistradoResponse> {
  const response = await apiFetch<UsuarioAutoregistradoApiResponse>(
    "/identidad/autoregistro/estudiante",
    { method: "POST", body: { nombre, email, password } satisfies Esquema<"AutoregistrarEstudianteRequest">, signal },
  )
  return mapearUsuarioAutoregistrado(response)
}
