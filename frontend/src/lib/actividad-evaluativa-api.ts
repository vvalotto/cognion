import { apiDescargar, apiFetch, type ArchivoDescargado } from "@/lib/api-client"
import type { Esquema, Omisible, Refinar } from "@/lib/api-contract"

export interface CrearActividadBody {
  materiaId: string
  fechaApertura: string
  fechaCierre: string
  cantidadPreguntas: number
  cantidadIntentosPermitidos: number
  titulo?: string
  /** Vacío/omitido = visible para todas las Comisiones de la Materia. */
  comisionesIds?: string[]
  /** Vacío/omitido = las preguntas salen de cualquier unidad temática del banco, combinable
   * con `tema` (AND). */
  unidadTematica?: string | null
  /** Vacío/omitido = las preguntas salen de cualquier tema del banco. */
  tema?: string | null
}

export interface ActividadResponse {
  id: string
  materiaId: string
  fechaApertura: string
  fechaCierre: string
  cantidadPreguntas: number
  cantidadIntentosPermitidos: number
  cerradaManualmente: boolean
  titulo: string
  comisionesIds: string[]
  unidadTematica: string | null
  tema: string | null
}

export type EstadoActividad = "en_curso" | "programada" | "cerrada"

export interface ActividadResumenResponse {
  id: string
  materiaId: string
  titulo: string
  fechaApertura: string
  fechaCierre: string
  cantidadPreguntas: number
  cantidadIntentosPermitidos: number
  estado: EstadoActividad
  cerradaManualmente: boolean
  cantidadEvaluacionesActivas: number
  cantidadEvaluacionesFinalizadas: number
  comisionesIds: string[]
  unidadTematica: string | null
  tema: string | null
}

export type EstadoVisible = "pendiente" | "todavia_no_abrio" | "cerrada" | "finalizada"

export interface ActividadVisibleResponse {
  id: string
  materiaId: string
  titulo: string
  fechaApertura: string
  fechaCierre: string
  estado: EstadoVisible
  evaluacionId: string | null
  /** La comisión del estudiante está cerrada: no puede iniciar la actividad (`US-MF-04a`). */
  comisionCerrada: boolean
}

export interface PreguntaAsignadaResponse {
  preguntaId: string
  orden: number
  enunciado: string
  opciones: string[] | null
}

export interface RespuestaConfirmadaResponse {
  preguntaId: string
  contenido: Record<string, unknown>
}

export interface EvaluacionResponse {
  id: string
  actividadId: string
  estudianteId: string
  preguntasAsignadas: PreguntaAsignadaResponse[]
  preguntasRespondidas: string[]
  respuestasConfirmadas: RespuestaConfirmadaResponse[]
  estado: string
  iniciadaEn: string
}

export interface RespuestaResponse {
  id: string
  preguntaId: string
  numeroIntento: number
  confirmadaEn: string
}

export interface DetallePreguntaRevisionResponse {
  preguntaId: string
  orden: number
  texto: string
  respondida: boolean
  contenidoPropio: Record<string, unknown> | null
  esCorrecta: boolean
  contenidoCorrecto: Record<string, unknown> | null
  opciones: string[] | null
}

export interface RevisionEvaluacionResponse {
  evaluacionId: string
  cantidadPreguntas: number
  cantidadCorrectas: number
  cantidadIncorrectas: number
  detalle: DetallePreguntaRevisionResponse[]
}

type ActividadApiResponse = Esquema<"ActividadResponse">

type ActividadResumenApiResponse = Refinar<Esquema<"ActividadResumenResponse">, { estado: EstadoActividad }>

type ActividadVisibleApiResponse = Refinar<Esquema<"ActividadVisibleResponse">, { estado: EstadoVisible }>

type EvaluacionApiResponse = Esquema<"EvaluacionResponse">

type RespuestaApiResponse = Esquema<"RespuestaResponse">

type RevisionEvaluacionApiResponse = Esquema<"RevisionEvaluacionResponse">

function mapearActividad(actividad: ActividadApiResponse): ActividadResponse {
  return {
    id: actividad.id,
    materiaId: actividad.materia_id,
    fechaApertura: actividad.fecha_apertura,
    fechaCierre: actividad.fecha_cierre,
    cantidadPreguntas: actividad.cantidad_preguntas,
    cantidadIntentosPermitidos: actividad.cantidad_intentos_permitidos,
    cerradaManualmente: actividad.cerrada_manualmente,
    titulo: actividad.titulo,
    comisionesIds: actividad.comisiones_ids,
    unidadTematica: actividad.unidad_tematica,
    tema: actividad.tema,
  }
}

function mapearActividadResumen(resumen: ActividadResumenApiResponse): ActividadResumenResponse {
  return {
    id: resumen.id,
    materiaId: resumen.materia_id,
    titulo: resumen.titulo,
    fechaApertura: resumen.fecha_apertura,
    fechaCierre: resumen.fecha_cierre,
    cantidadPreguntas: resumen.cantidad_preguntas,
    cantidadIntentosPermitidos: resumen.cantidad_intentos_permitidos,
    estado: resumen.estado,
    cerradaManualmente: resumen.cerrada_manualmente,
    cantidadEvaluacionesActivas: resumen.cantidad_evaluaciones_activas,
    cantidadEvaluacionesFinalizadas: resumen.cantidad_evaluaciones_finalizadas,
    comisionesIds: resumen.comisiones_ids,
    unidadTematica: resumen.unidad_tematica,
    tema: resumen.tema,
  }
}

function mapearActividadVisible(visible: ActividadVisibleApiResponse): ActividadVisibleResponse {
  return {
    id: visible.id,
    materiaId: visible.materia_id,
    titulo: visible.titulo,
    fechaApertura: visible.fecha_apertura,
    fechaCierre: visible.fecha_cierre,
    estado: visible.estado,
    evaluacionId: visible.evaluacion_id,
    comisionCerrada: visible.comision_cerrada,
  }
}

function mapearEvaluacion(evaluacion: EvaluacionApiResponse): EvaluacionResponse {
  return {
    id: evaluacion.id,
    actividadId: evaluacion.actividad_id,
    estudianteId: evaluacion.estudiante_id,
    preguntasAsignadas: evaluacion.preguntas_asignadas.map((p) => ({
      preguntaId: p.pregunta_id,
      orden: p.orden,
      enunciado: p.enunciado,
      opciones: p.opciones,
    })),
    preguntasRespondidas: evaluacion.preguntas_respondidas,
    respuestasConfirmadas: evaluacion.respuestas_confirmadas.map((r) => ({
      preguntaId: r.pregunta_id,
      contenido: r.contenido,
    })),
    estado: evaluacion.estado,
    iniciadaEn: evaluacion.iniciada_en,
  }
}

function mapearRevision(revision: RevisionEvaluacionApiResponse): RevisionEvaluacionResponse {
  return {
    evaluacionId: revision.evaluacion_id,
    cantidadPreguntas: revision.cantidad_preguntas,
    cantidadCorrectas: revision.cantidad_correctas,
    cantidadIncorrectas: revision.cantidad_incorrectas,
    detalle: revision.detalle.map((fila) => ({
      preguntaId: fila.pregunta_id,
      orden: fila.orden,
      texto: fila.texto,
      respondida: fila.respondida,
      contenidoPropio: fila.contenido_propio,
      esCorrecta: fila.es_correcta,
      contenidoCorrecto: fila.contenido_correcto,
      opciones: fila.opciones,
    })),
  }
}

/** Cliente API del BC Actividad Evaluativa — reutiliza `apiFetch` (JWT/401/403 de `US-1.1.6`). */

export async function crearActividad(
  body: CrearActividadBody,
  signal?: AbortSignal,
): Promise<ActividadResponse> {
  const response = await apiFetch<ActividadApiResponse>("/actividades", {
    method: "POST",
    body: {
      materia_id: body.materiaId,
      fecha_apertura: body.fechaApertura,
      fecha_cierre: body.fechaCierre,
      cantidad_preguntas: body.cantidadPreguntas,
      cantidad_intentos_permitidos: body.cantidadIntentosPermitidos,
      titulo: body.titulo,
      comisiones_ids: body.comisionesIds ?? [],
      unidad_tematica: body.unidadTematica ?? null,
      tema: body.tema ?? null,
    } satisfies Omisible<Esquema<"CrearActividadRequest">, "titulo">,
    signal,
  })
  return mapearActividad(response)
}

export async function listarActividades(
  materiaId: string,
  signal?: AbortSignal,
): Promise<ActividadResumenResponse[]> {
  const params = new URLSearchParams({ materia_id: materiaId })
  const response = await apiFetch<ActividadResumenApiResponse[]>(`/actividades?${params}`, {
    signal,
  })
  return response.map(mapearActividadResumen)
}

export async function obtenerActividad(
  actividadId: string,
  signal?: AbortSignal,
): Promise<ActividadResumenResponse> {
  const response = await apiFetch<ActividadResumenApiResponse>(`/actividades/${actividadId}`, {
    signal,
  })
  return mapearActividadResumen(response)
}

export async function listarActividadesVisibles(
  materiaId: string,
  signal?: AbortSignal,
): Promise<ActividadVisibleResponse[]> {
  const params = new URLSearchParams({ materia_id: materiaId })
  const response = await apiFetch<ActividadVisibleApiResponse[]>(
    `/actividades/mis-actividades?${params}`,
    { signal },
  )
  return response.map(mapearActividadVisible)
}

export async function modificarPeriodoDisponibilidad(
  actividadId: string,
  nuevaFechaCierre: string,
  signal?: AbortSignal,
): Promise<ActividadResponse> {
  const response = await apiFetch<ActividadApiResponse>(`/actividades/${actividadId}/periodo`, {
    method: "PATCH",
    body: { nueva_fecha_cierre: nuevaFechaCierre } satisfies Esquema<"ModificarPeriodoDisponibilidadRequest">,
    signal,
  })
  return mapearActividad(response)
}

export async function modificarTitulo(
  actividadId: string,
  nuevoTitulo: string,
  signal?: AbortSignal,
): Promise<ActividadResponse> {
  const response = await apiFetch<ActividadApiResponse>(`/actividades/${actividadId}/titulo`, {
    method: "PATCH",
    body: { nuevo_titulo: nuevoTitulo } satisfies Esquema<"ModificarTituloRequest">,
    signal,
  })
  return mapearActividad(response)
}

/** Elimina una actividad sin evaluaciones (`US-MF-02`); 422 si alguien ya la inició. */
export async function eliminarActividad(
  actividadId: string,
  avisarEstudiantes: boolean,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch<void>(`/actividades/${actividadId}/eliminar`, {
    method: "POST",
    body: { avisar_estudiantes: avisarEstudiantes } satisfies Esquema<"EliminarActividadRequest">,
    signal,
  })
}

export async function cerrarActividad(
  actividadId: string,
  signal?: AbortSignal,
): Promise<ActividadResponse> {
  const response = await apiFetch<ActividadApiResponse>(`/actividades/${actividadId}/cerrar`, {
    method: "POST",
    signal,
  })
  return mapearActividad(response)
}

export async function iniciarEvaluacion(
  actividadId: string,
  signal?: AbortSignal,
): Promise<EvaluacionResponse> {
  const response = await apiFetch<EvaluacionApiResponse>("/evaluaciones", {
    method: "POST",
    body: { actividad_id: actividadId } satisfies Esquema<"IniciarEvaluacionRequest">,
    signal,
  })
  return mapearEvaluacion(response)
}

export async function registrarRespuesta(
  evaluacionId: string,
  preguntaId: string,
  contenido: Record<string, unknown>,
  signal?: AbortSignal,
): Promise<RespuestaResponse> {
  const response = await apiFetch<RespuestaApiResponse>(
    `/evaluaciones/${evaluacionId}/respuestas`,
    { method: "POST", body: { pregunta_id: preguntaId, contenido } satisfies Esquema<"RegistrarRespuestaRequest">, signal },
  )
  return {
    id: response.id,
    preguntaId: response.pregunta_id,
    numeroIntento: response.numero_intento,
    confirmadaEn: response.confirmada_en,
  }
}

export async function suspenderEvaluacion(
  evaluacionId: string,
  signal?: AbortSignal,
): Promise<EvaluacionResponse> {
  const response = await apiFetch<EvaluacionApiResponse>(
    `/evaluaciones/${evaluacionId}/suspender`,
    { method: "POST", signal },
  )
  return mapearEvaluacion(response)
}

export async function reanudarEvaluacion(
  evaluacionId: string,
  signal?: AbortSignal,
): Promise<EvaluacionResponse> {
  const response = await apiFetch<EvaluacionApiResponse>(
    `/evaluaciones/${evaluacionId}/reanudar`,
    { method: "POST", signal },
  )
  return mapearEvaluacion(response)
}

export async function finalizarEvaluacion(
  evaluacionId: string,
  signal?: AbortSignal,
): Promise<EvaluacionResponse> {
  const response = await apiFetch<EvaluacionApiResponse>(
    `/evaluaciones/${evaluacionId}/finalizar`,
    { method: "POST", signal },
  )
  return mapearEvaluacion(response)
}

export async function obtenerRevision(
  evaluacionId: string,
  signal?: AbortSignal,
): Promise<RevisionEvaluacionResponse> {
  const response = await apiFetch<RevisionEvaluacionApiResponse>(
    `/evaluaciones/${evaluacionId}/revision`,
    { signal },
  )
  return mapearRevision(response)
}

/** Descarga la constancia en PDF de una evaluación finalizada (`US-MF-03`). */
export async function descargarConstancia(
  evaluacionId: string,
  signal?: AbortSignal,
): Promise<ArchivoDescargado> {
  return apiDescargar(`/evaluaciones/${evaluacionId}/constancia`, { signal })
}
