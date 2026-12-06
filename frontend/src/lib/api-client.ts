import { API_BASE_URL } from "@/lib/config"
import { getSession } from "@/lib/session"
import { avisarSesionRechazada } from "@/lib/sesion-perdida"

export class ApiError extends Error {
  status: number
  detail?: unknown

  constructor(status: number, message: string, detail?: unknown) {
    super(message)
    this.name = "ApiError"
    this.status = status
    this.detail = detail
  }
}

export interface ApiFetchOptions extends Omit<RequestInit, "body"> {
  body?: unknown
  /**
   * Si es `false`, un 401 no limpia la sesión ni navega a `/login` — se propaga como
   * `ApiError` normal. Uso excepcional: endpoints donde un 401 no significa "sesión
   * inválida" sino un rechazo puntual de la acción (`cambiarPassword`, `US-2.2.8`).
   * Default `true` — no cambia el comportamiento de ningún caller existente.
   */
  handleUnauthorized?: boolean
}

/**
 * Cliente HTTP del backend — adjunta el JWT de la sesión (si existe) y traduce las
 * respuestas de error a `ApiError`.
 *
 * Un 401 se avisa a `sesion-perdida` (limpia la sesión y lleva a `/login`) — ningún caller necesita
 * manejarlo caso por caso, salvo que pase `handleUnauthorized: false`. Un 403 se propaga tal cual con
 * el mensaje genérico que ya devuelve el backend (`US-1.1.5`), sin agregar detalle del
 * recurso solicitado.
 */
export async function apiFetch<T>(path: string, options: ApiFetchOptions = {}): Promise<T> {
  const response = await pedir(path, options)

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

/** Un archivo recibido del servidor y el nombre con el que se guarda (`Content-Disposition`). */
export interface ArchivoDescargado {
  contenido: Blob
  nombre: string | null
}

/**
 * Pide un archivo binario (un PDF, por ejemplo) con la misma autenticación y el mismo manejo de errores
 * que `apiFetch`. `apiFetch` solo lee JSON; el nombre del archivo sale del `Content-Disposition`.
 */
export async function apiDescargar(
  path: string,
  options: ApiFetchOptions = {},
): Promise<ArchivoDescargado> {
  const response = await pedir(path, options)
  return {
    contenido: await response.blob(),
    nombre: nombreDeArchivo(response.headers.get("Content-Disposition")),
  }
}

function nombreDeArchivo(contentDisposition: string | null): string | null {
  const coincidencia = contentDisposition?.match(/filename="?([^";]+)"?/i)
  return coincidencia?.[1] ?? null
}

async function pedir(path: string, options: ApiFetchOptions): Promise<Response> {
  const session = getSession()
  const headers = new Headers(options.headers)
  headers.set("Content-Type", "application/json")
  if (session) {
    headers.set("Authorization", `Bearer ${session.token}`)
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
  })

  if (response.status === 401 && options.handleUnauthorized !== false) {
    avisarSesionRechazada(session?.token ?? null)
    const { message, detail } = await extractError(response)
    throw new ApiError(401, message, detail)
  }

  if (!response.ok) {
    const { message, detail } = await extractError(response)
    throw new ApiError(response.status, message, detail)
  }

  return response
}

interface ExtractedError {
  message: string
  detail?: unknown
}

async function extractError(response: Response): Promise<ExtractedError> {
  try {
    const body: unknown = await response.json()
    if (body && typeof body === "object" && "detail" in body) {
      const detail = (body as { detail: unknown }).detail
      if (typeof detail === "string") return { message: detail }
      // La validación del formulario del servidor (Pydantic) devuelve el detalle como lista de objetos en inglés:
      // no se muestra tal cual, pero tampoco como "Error inesperado." (spike #595).
      if (Array.isArray(detail)) {
        return {
          message: "Revisá los datos ingresados: hay campos incompletos o con un formato inválido.",
          detail,
        }
      }
      if (detail && typeof detail === "object" && "mensaje" in detail) {
        const mensaje = (detail as { mensaje: unknown }).mensaje
        if (typeof mensaje === "string") return { message: mensaje, detail }
      }
    }
  } catch {
    // respuesta sin body JSON — se usa el mensaje genérico
  }
  return { message: "Error inesperado." }
}
