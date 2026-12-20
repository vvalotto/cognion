import { ApiError, apiFetch } from "@/lib/api-client"
import { obtenerUsuarioId } from "@/lib/session"
import type { Esquema, Refinar } from "@/lib/api-contract"

export interface ComisionResumenResponse {
  id: string
  horario: string
  docentesAsignados: string[]
  activa: boolean
  cerrada: boolean
}

type ComisionResumenApiResponse = Esquema<"ComisionResumenResponse">

export type EstudianteResumenResponse = Esquema<"EstudianteResumenResponse">

/**
 * Cliente API de consulta de comisiones/estudiantes (`US-4.2.2`, consumido por
 * Docente/Analytics) — `docentesAsignados` agregado en `US-ADJ-23` para la pantalla de
 * Comisiones del Administrador.
 */
/**
 * Lista las comisiones activas de una materia; con `incluirInactivas: true` también trae
 * las deshabilitadas — lo usa la pantalla de gestión de Comisiones, que permite
 * reactivarlas.
 */
export async function listarComisionesPorMateria(
  materiaId: string,
  signal?: AbortSignal,
  incluirInactivas = false,
): Promise<ComisionResumenResponse[]> {
  const query = incluirInactivas ? "?incluir_inactivas=true" : ""
  const response = await apiFetch<ComisionResumenApiResponse[]>(
    `/materias/${materiaId}/comisiones${query}`,
    { signal },
  )
  return response.map((comision) => ({
    id: comision.id,
    horario: comision.horario,
    docentesAsignados: comision.docentes_asignados,
    activa: comision.activa,
    cerrada: comision.cerrada,
  }))
}

export interface EstudianteEnOtraComision {
  nombre: string
  horario: string
}

/** Abrir la comisión dejaría a alguien en dos abiertas de la misma materia (`US-13.3.3`). */
export class EstudiantesEnOtraComisionError extends Error {
  estudiantes: EstudianteEnOtraComision[]

  constructor(estudiantes: EstudianteEnOtraComision[]) {
    super("Estos estudiantes ya cursan la materia en otra comisión abierta.")
    this.name = "EstudiantesEnOtraComisionError"
    this.estudiantes = estudiantes
  }
}

/** Reabrir y reactivar comparten el rechazo por estudiantes en otra comisión. */
async function abrirComision(
  comisionId: string,
  accion: "activar" | "reabrir",
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  try {
    const response = await apiFetch<ComisionDetalleApiResponse>(
      `/comisiones/${comisionId}/${accion}`,
      { method: "POST", signal },
    )
    return mapearDetalle(response)
  } catch (err) {
    const detalle = err instanceof ApiError && err.status === 422 ? err.detail : null
    if (
      detalle &&
      typeof detalle === "object" &&
      (detalle as { codigo?: unknown }).codigo === "comision_con_estudiantes_en_otra"
    ) {
      throw new EstudiantesEnOtraComisionError(
        (detalle as { estudiantes: EstudianteEnOtraComision[] }).estudiantes,
      )
    }
    throw err
  }
}

/** Reactiva una comisión deshabilitada. */
export async function activarComision(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  return abrirComision(comisionId, "activar", signal)
}

export async function listarEstudiantesDeComision(
  comisionId: string,
  signal?: AbortSignal,
): Promise<EstudianteResumenResponse[]> {
  return apiFetch<EstudianteResumenResponse[]>(`/comisiones/${comisionId}/estudiantes`, {
    signal,
  })
}

/** El docente o el administrador dan de baja a un inscripto; lo rendido se conserva (`US-13.3.1`). */
export async function darDeBajaEstudiante(
  comisionId: string,
  estudianteId: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch<void>(`/comisiones/${comisionId}/estudiantes/${estudianteId}`, {
    method: "DELETE",
    signal,
  })
}

type ComisionResponse = Esquema<"ComisionResponse">

/**
 * Crea una comisión (`US-ADJ-24`) — `administrador_id` se resuelve del JWT de la sesión
 * actual, sin pedírselo al usuario en el formulario.
 */
export async function crearComision(
  materiaId: string,
  horario: string,
  signal?: AbortSignal,
): Promise<ComisionResponse> {
  return apiFetch<ComisionResponse>("/comisiones", {
    method: "POST",
    body: {
      materia_id: materiaId,
      horario,
      // Sin sesión no hay id: el backend lo rechaza con 422, igual que con `null`.
      administrador_id: obtenerUsuarioId() ?? "",
    } satisfies Esquema<"CrearComisionRequest">,
    signal,
  })
}

export interface ComisionDetalleResponse {
  id: string
  materiaId: string
  horario: string
  docentesAsignados: string[]
  activa: boolean
  cerrada: boolean
  cerradaPorNombre: string | null
  cerradaEn: string | null
  reabiertaPorNombre: string | null
  reabiertaEn: string | null
}

type ComisionDetalleApiResponse = Esquema<"ComisionResponse">

function mapearDetalle(response: ComisionDetalleApiResponse): ComisionDetalleResponse {
  return {
    id: response.id,
    materiaId: response.materia_id,
    horario: response.horario,
    activa: response.activa,
    docentesAsignados: response.docentes_asignados,
    cerrada: response.cerrada,
    cerradaPorNombre: response.cerrada_por_nombre ?? null,
    cerradaEn: response.cerrada_en,
    reabiertaPorNombre: response.reabierta_por_nombre ?? null,
    reabiertaEn: response.reabierta_en,
  }
}

/** Detalle de una comisión puntual (`US-ADJ-25`) — horario + docentes asignados. */
export async function obtenerComision(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  const response = await apiFetch<ComisionDetalleApiResponse>(`/comisiones/${comisionId}`, {
    signal,
  })
  return mapearDetalle(response)
}

/**
 * Lo que impidió cerrar la comisión (`US-MF-04a`): cuántas evaluaciones, sesiones en vivo y actividades (`US-RT-03`) siguen sin terminar.
 * Lo arma `cerrarComision` a partir del 422 con código `comision_con_trabajo_en_curso`.
 */
export class TrabajoEnCursoError extends Error {
  evaluaciones: number
  sesiones: number
  actividades: number

  constructor(evaluaciones: number, sesiones: number, actividades: number) {
    super("La comisión tiene trabajo en curso.")
    this.name = "TrabajoEnCursoError"
    this.evaluaciones = evaluaciones
    this.sesiones = sesiones
    this.actividades = actividades
  }
}

/** Cierra la comisión (`US-MF-04a`); si hay trabajo en curso lanza `TrabajoEnCursoError` con las cantidades. */
export async function cerrarComision(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  try {
    const response = await apiFetch<ComisionDetalleApiResponse>(
      `/comisiones/${comisionId}/cerrar`,
      { method: "POST", signal },
    )
    return mapearDetalle(response)
  } catch (err) {
    const detalle = err instanceof ApiError && err.status === 422 ? err.detail : null
    if (
      detalle &&
      typeof detalle === "object" &&
      (detalle as { codigo?: unknown }).codigo === "comision_con_trabajo_en_curso"
    ) {
      const { evaluaciones, sesiones, actividades } = detalle as {
        evaluaciones: number
        sesiones: number
        actividades: number
      }
      throw new TrabajoEnCursoError(evaluaciones, sesiones, actividades)
    }
    throw err
  }
}

/** Reabre una comisión cerrada (`US-MF-04a`). */
export async function reabrirComision(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  return abrirComision(comisionId, "reabrir", signal)
}

/** Asigna un Docente a una comisión (`US-ADJ-25`) — idempotente del lado del backend. */
export async function asignarDocente(
  comisionId: string,
  docenteId: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  const response = await apiFetch<ComisionDetalleApiResponse>(
    `/comisiones/${comisionId}/docentes`,
    { method: "POST", body: { docente_id: docenteId } satisfies Esquema<"AsignarDocenteRequest">, signal },
  )
  return mapearDetalle(response)
}

/** Corrige el horario de una comisión existente. */
/**
 * Elimina una comisión, o la deshabilita si tiene estudiantes inscriptos (respuesta 200 en
 * ese caso; 204 sin cuerpo si se borró físicamente — de cualquier forma, deja de aparecer
 * en el listado).
 */
export async function eliminarComision(comisionId: string, signal?: AbortSignal): Promise<void> {
  await apiFetch<void>(`/comisiones/${comisionId}`, { method: "DELETE", signal })
}

export async function editarComision(
  comisionId: string,
  horario: string,
  signal?: AbortSignal,
): Promise<ComisionDetalleResponse> {
  const response = await apiFetch<ComisionDetalleApiResponse>(`/comisiones/${comisionId}`, {
    method: "PATCH",
    body: { horario } satisfies Esquema<"EditarComisionRequest">,
    signal,
  })
  return mapearDetalle(response)
}

export interface InvitacionResponse {
  id: string
  comisionId: string
  docenteId: string
  expiraEn: string
  token: string
}

type InvitacionApiResponse = Esquema<"InvitacionResponse">

/**
 * Genera una invitación para que el Docente comparta el link manualmente (`US-ADJ-26`) — sin
 * `email_destinatario`, el backend omite el envío de email y solo devuelve el `token`.
 */
export async function generarInvitacion(
  comisionId: string,
  docenteId: string,
  signal?: AbortSignal,
): Promise<InvitacionResponse> {
  const response = await apiFetch<InvitacionApiResponse>(
    `/comisiones/${comisionId}/invitaciones`,
    { method: "POST", body: { docente_id: docenteId } satisfies Esquema<"GenerarInvitacionRequest">, signal },
  )
  return {
    id: response.id,
    comisionId: response.comision_id,
    docenteId: response.docente_id,
    expiraEn: response.expira_en,
    token: response.token,
  }
}

/** Duraciones elegibles de un link grupal, en minutos (`US-ADJ-67`); la de 1 hora es la de por defecto. */
export const DURACIONES_INVITACION_GRUPAL = [
  { minutos: 15, etiqueta: "15 minutos" },
  { minutos: 60, etiqueta: "1 hora" },
  { minutos: 1440, etiqueta: "1 día" },
] as const

export const DURACION_INVITACION_GRUPAL_POR_DEFECTO = 60

export type EstadoInvitacionGrupal = "vigente" | "vencida" | "revocada"

export interface InvitacionGrupalEstado {
  id: string
  estado: EstadoInvitacionGrupal
  /** Solo viaja mientras el link está vigente. */
  token: string | null
  generadaEn: string
  expiraEn: string
  usos: number
}

type InvitacionGrupalEstadoApiResponse = Refinar<Esquema<"InvitacionGrupalEstadoResponse">, { estado: EstadoInvitacionGrupal }>

type InvitacionGrupalApiResponse = Esquema<"InvitacionGrupalResponse">

function mapearEstadoInvitacionGrupal(r: InvitacionGrupalEstadoApiResponse): InvitacionGrupalEstado {
  return {
    id: r.id,
    estado: r.estado,
    token: r.token,
    generadaEn: r.generada_en,
    expiraEn: r.expira_en,
    usos: r.usos,
  }
}

/** Genera el link grupal de la comisión y desactiva el vigente anterior (`US-ADJ-67`). */
export async function generarInvitacionGrupal(
  comisionId: string,
  duracionMinutos: number,
  signal?: AbortSignal,
): Promise<InvitacionGrupalEstado> {
  const response = await apiFetch<InvitacionGrupalApiResponse>(
    `/comisiones/${comisionId}/invitaciones-grupales`,
    { method: "POST", body: { duracion_minutos: duracionMinutos } satisfies Esquema<"GenerarInvitacionGrupalRequest">, signal },
  )
  return {
    id: response.id,
    estado: "vigente",
    token: response.token,
    generadaEn: new Date().toISOString(),
    expiraEn: response.expira_en,
    usos: 0,
  }
}

/** Último link grupal de la comisión, o `null` si nunca generó uno (`US-ADJ-67`). */
export async function obtenerUltimaInvitacionGrupal(
  comisionId: string,
  signal?: AbortSignal,
): Promise<InvitacionGrupalEstado | null> {
  const response = await apiFetch<InvitacionGrupalEstadoApiResponse | null>(
    `/comisiones/${comisionId}/invitaciones-grupales/ultima`,
    { signal },
  )
  return response === null ? null : mapearEstadoInvitacionGrupal(response)
}

/** Desactiva el link grupal; quienes ya se registraron no se ven afectados (`US-ADJ-67`). */
export async function desactivarInvitacionGrupal(
  comisionId: string,
  invitacionId: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch<void>(
    `/comisiones/${comisionId}/invitaciones-grupales/${invitacionId}/revocar`,
    { method: "POST", signal },
  )
}

/** Si el rechazo de una baja o de un cambio es por una evaluación a medias (`US-13.3.1`). */
export function tieneEvaluacionSinTerminar(error: unknown): boolean {
  if (!(error instanceof ApiError) || typeof error.detail !== "object") return false
  return (error.detail as { codigo?: string } | null)?.codigo === "tiene_evaluacion_sin_terminar"
}
