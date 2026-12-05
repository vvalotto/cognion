import { apiFetch } from "@/lib/api-client"
import type { Esquema, Refinar } from "@/lib/api-contract"

export type EstadoSesionEnVivo = "en_espera" | "en_curso" | "finalizada" | "cancelada"

/** Valor que manda el backend (`EstadoSesionEnVivo` de `actividad_evaluativa_en_vivo.py`). */
type EstadoSesionEnVivoApi = Esquema<"EstadoSesionEnVivo">

const ESTADO_DESDE_API: Record<EstadoSesionEnVivoApi, EstadoSesionEnVivo> = {
  EnEspera: "en_espera",
  EnCurso: "en_curso",
  Finalizada: "finalizada",
  Cancelada: "cancelada",
}

/**
 * Traduce el estado del backend al del cliente. Hallazgo de la UAT E2E de `US-6.3.10`: el cliente
 * tipaba `en_espera`/`en_curso`/`finalizada` pero el backend manda `EnEspera`/`EnCurso`/`Finalizada`,
 * y ninguna comparación de estado funcionaba en el navegador real (los mocks usaban el formato del cliente).
 */
function mapearEstado(estado: EstadoSesionEnVivoApi): EstadoSesionEnVivo {
  return ESTADO_DESDE_API[estado]
}

export interface CrearSesionBody {
  comisionId: string
  cantidadPreguntas: number
  tiempoLimitePorPreguntaSegundos: number
  unidadTematica?: string | null
  tema?: string | null
}

export interface SesionEnVivoResponse {
  id: string
  comisionId: string
  materiaId: string
  unidadTematica: string | null
  tema: string | null
  cantidadPreguntas: number
  tiempoLimitePorPreguntaSegundos: number
  estado: EstadoSesionEnVivo
  preguntaActualIndice: number | null
}

export interface ParticipacionEnVivoResponse {
  sesionId: string
  estudianteId: string
  unidoEn: string
}

export interface RespuestaEnVivoResponse {
  esCorrecta: boolean
  puntaje: number
  puntajeAcumulado: number
}

export interface RespuestaCorrectaResponse {
  contenido: Record<string, unknown>
  texto: string
  opciones: string[] | null
}

export interface PreguntaActualResponse {
  preguntaId: string
  enunciado: string
  tipo: string
  opciones: string[] | null
  respuestaCorrecta: RespuestaCorrectaResponse | null
}

export interface OpcionDistribuidaResponse {
  opcion: string
  cantidad: number
}

export interface RankingItemResponse {
  posicion: number
  estudianteId: string
  puntajeAcumulado: number
  nombre: string
}

export interface ResultadoPreguntaResponse {
  distribucion: OpcionDistribuidaResponse[]
  ranking: RankingItemResponse[]
}

export interface EstadoSesionEnVivoResponse {
  estado: EstadoSesionEnVivo
  comisionId: string
  cantidadPreguntas: number
  tiempoLimitePorPreguntaSegundos: number
  preguntaActualIndice: number | null
  opcionesMostradas: boolean
  opcionesMostradasEn: string | null
  preguntaActualCerrada: boolean
  preguntaActual: PreguntaActualResponse | null
  yaRespondio: boolean | null
  puntajeAcumulado: number | null
  totalParticipantes: number
  cantidadRespuestas: number
  resultadoPregunta: ResultadoPreguntaResponse | null
}

export interface ParticipanteResponse {
  estudianteId: string
  unidoEn: string
  nombre: string
}

export interface SesionEnVivoResumenResponse {
  id: string
  comisionId: string
  materiaId: string
  materiaNombre: string
  cantidadPreguntas: number
  tiempoLimitePorPreguntaSegundos: number
  estado: EstadoSesionEnVivo
  unidadTematica: string | null
  tema: string | null
  creadaEn: string
}

type SesionEnVivoApiResponse = Refinar<Esquema<"SesionEnVivoResponse">, { estado: EstadoSesionEnVivoApi }>

type ParticipacionEnVivoApiResponse = Esquema<"ParticipacionEnVivoResponse">

type RespuestaEnVivoApiResponse = Esquema<"RespuestaEnVivoResponse">

type RespuestaCorrectaApiResponse = Esquema<"RespuestaCorrectaResponse">

type PreguntaActualApiResponse = Esquema<"PreguntaActualResponse">

type RankingItemApiResponse = Esquema<"RankingItemResponse">

type ResultadoPreguntaApiResponse = Esquema<"ResultadoPreguntaResponse">

type EstadoSesionEnVivoApiResponse = Refinar<
  Esquema<"EstadoSesionEnVivoResponse">,
  { estado: EstadoSesionEnVivoApi }
>

type ParticipanteApiResponse = Esquema<"ParticipanteResponse">

type SesionEnVivoResumenApiResponse = Refinar<Esquema<"SesionEnVivoResumenResponse">, { estado: EstadoSesionEnVivoApi }>

function mapearSesion(sesion: SesionEnVivoApiResponse): SesionEnVivoResponse {
  return {
    id: sesion.id,
    comisionId: sesion.comision_id,
    materiaId: sesion.materia_id,
    unidadTematica: sesion.unidad_tematica,
    tema: sesion.tema,
    cantidadPreguntas: sesion.cantidad_preguntas,
    tiempoLimitePorPreguntaSegundos: sesion.tiempo_limite_por_pregunta_segundos,
    estado: mapearEstado(sesion.estado),
    preguntaActualIndice: sesion.pregunta_actual_indice ?? null,
  }
}

function mapearParticipacion(
  participacion: ParticipacionEnVivoApiResponse,
): ParticipacionEnVivoResponse {
  return {
    sesionId: participacion.sesion_id,
    estudianteId: participacion.estudiante_id,
    unidoEn: participacion.unido_en,
  }
}

function mapearRespuesta(respuesta: RespuestaEnVivoApiResponse): RespuestaEnVivoResponse {
  return {
    esCorrecta: respuesta.es_correcta,
    puntaje: respuesta.puntaje,
    puntajeAcumulado: respuesta.puntaje_acumulado,
  }
}

function mapearRespuestaCorrecta(
  respuestaCorrecta: RespuestaCorrectaApiResponse,
): RespuestaCorrectaResponse {
  return {
    contenido: respuestaCorrecta.contenido,
    texto: respuestaCorrecta.texto,
    opciones: respuestaCorrecta.opciones,
  }
}

function mapearPreguntaActual(pregunta: PreguntaActualApiResponse): PreguntaActualResponse {
  return {
    preguntaId: pregunta.pregunta_id,
    enunciado: pregunta.enunciado,
    tipo: pregunta.tipo,
    opciones: pregunta.opciones ?? null,
    respuestaCorrecta: pregunta.respuesta_correcta
      ? mapearRespuestaCorrecta(pregunta.respuesta_correcta)
      : null,
  }
}

function mapearRankingItem(item: RankingItemApiResponse): RankingItemResponse {
  return {
    posicion: item.posicion,
    estudianteId: item.estudiante_id,
    puntajeAcumulado: item.puntaje_acumulado,
    nombre: item.nombre,
  }
}

function mapearResultadoPregunta(
  resultado: ResultadoPreguntaApiResponse,
): ResultadoPreguntaResponse {
  return {
    distribucion: resultado.distribucion.map((fila) => ({
      opcion: fila.opcion,
      cantidad: fila.cantidad,
    })),
    ranking: resultado.ranking.map(mapearRankingItem),
  }
}

function mapearEstadoSesion(estado: EstadoSesionEnVivoApiResponse): EstadoSesionEnVivoResponse {
  return {
    estado: mapearEstado(estado.estado),
    comisionId: estado.comision_id,
    cantidadPreguntas: estado.cantidad_preguntas,
    tiempoLimitePorPreguntaSegundos: estado.tiempo_limite_por_pregunta_segundos,
    preguntaActualIndice: estado.pregunta_actual_indice,
    opcionesMostradas: estado.opciones_mostradas,
    opcionesMostradasEn: estado.opciones_mostradas_en,
    preguntaActualCerrada: estado.pregunta_actual_cerrada,
    preguntaActual: estado.pregunta_actual ? mapearPreguntaActual(estado.pregunta_actual) : null,
    yaRespondio: estado.ya_respondio ?? null,
    puntajeAcumulado: estado.puntaje_acumulado ?? null,
    totalParticipantes: estado.total_participantes,
    cantidadRespuestas: estado.cantidad_respuestas,
    resultadoPregunta: estado.resultado_pregunta
      ? mapearResultadoPregunta(estado.resultado_pregunta)
      : null,
  }
}

function mapearParticipante(participante: ParticipanteApiResponse): ParticipanteResponse {
  return {
    estudianteId: participante.estudiante_id,
    unidoEn: participante.unido_en,
    nombre: participante.nombre,
  }
}

function mapearSesionResumen(
  resumen: SesionEnVivoResumenApiResponse,
): SesionEnVivoResumenResponse {
  return {
    id: resumen.id,
    comisionId: resumen.comision_id,
    materiaId: resumen.materia_id,
    materiaNombre: resumen.materia_nombre,
    cantidadPreguntas: resumen.cantidad_preguntas,
    tiempoLimitePorPreguntaSegundos: resumen.tiempo_limite_por_pregunta_segundos,
    estado: mapearEstado(resumen.estado),
    unidadTematica: resumen.unidad_tematica,
    tema: resumen.tema,
    creadaEn: resumen.creada_en,
  }
}

/** Cliente API del modo en vivo — reutiliza `apiFetch` (JWT/401/403 de `US-1.1.6`). */

export async function crearSesion(
  body: CrearSesionBody,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>("/sesiones-en-vivo", {
    method: "POST",
    body: {
      comision_id: body.comisionId,
      cantidad_preguntas: body.cantidadPreguntas,
      tiempo_limite_por_pregunta_segundos: body.tiempoLimitePorPreguntaSegundos,
      unidad_tematica: body.unidadTematica ?? null,
      tema: body.tema ?? null,
    } satisfies Esquema<"CrearSesionEnVivoRequest">,
    signal,
  })
  return mapearSesion(response)
}

export async function iniciarSesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/iniciar`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

export async function mostrarOpciones(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/mostrar-opciones`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

export async function cerrarPregunta(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/cerrar-pregunta`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

export async function avanzarPregunta(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/avanzar`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

export async function finalizarSesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/finalizar`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

/** Cancela una sesión que todavía no se inició (`US-ADJ-58`); 422 si ya se inició o ya estaba cancelada. */
export async function cancelarSesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResponse> {
  const response = await apiFetch<SesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/cancelar`,
    { method: "POST", signal },
  )
  return mapearSesion(response)
}

/** Elimina una sesión que nunca se inició (`US-MF-02`); 422 si ya se inició. */
export async function eliminarSesion(sesionId: string, signal?: AbortSignal): Promise<void> {
  await apiFetch<void>(`/sesiones-en-vivo/${sesionId}/eliminar`, { method: "POST", signal })
}

export async function unirseASesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<ParticipacionEnVivoResponse> {
  const response = await apiFetch<ParticipacionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/unirse`,
    { method: "POST", signal },
  )
  return mapearParticipacion(response)
}

export async function responderPregunta(
  sesionId: string,
  preguntaId: string,
  contenido: Record<string, unknown>,
  signal?: AbortSignal,
): Promise<RespuestaEnVivoResponse> {
  const response = await apiFetch<RespuestaEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}/responder`,
    { method: "POST", body: { pregunta_id: preguntaId, contenido } satisfies Esquema<"ResponderEnVivoRequest">, signal },
  )
  return mapearRespuesta(response)
}

export async function obtenerEstadoSesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<EstadoSesionEnVivoResponse> {
  const response = await apiFetch<EstadoSesionEnVivoApiResponse>(
    `/sesiones-en-vivo/${sesionId}`,
    { signal },
  )
  return mapearEstadoSesion(response)
}

export async function listarParticipantes(
  sesionId: string,
  signal?: AbortSignal,
): Promise<ParticipanteResponse[]> {
  const response = await apiFetch<ParticipanteApiResponse[]>(
    `/sesiones-en-vivo/${sesionId}/participantes`,
    { signal },
  )
  return response.map(mapearParticipante)
}

export async function obtenerRankingSesion(
  sesionId: string,
  signal?: AbortSignal,
): Promise<RankingItemResponse[]> {
  const response = await apiFetch<RankingItemApiResponse[]>(
    `/sesiones-en-vivo/${sesionId}/ranking`,
    { signal },
  )
  return response.map(mapearRankingItem)
}

/**
 * Sin `comisionId` no manda el query param: para el Estudiante el backend resuelve su propia
 * Comisión (`US-6.3.2`); el Docente siempre la indica.
 */
export async function listarSesionesEnVivo(
  comisionId?: string,
  signal?: AbortSignal,
): Promise<SesionEnVivoResumenResponse[]> {
  const query = comisionId ? `?${new URLSearchParams({ comision_id: comisionId })}` : ""
  const response = await apiFetch<SesionEnVivoResumenApiResponse[]>(`/sesiones-en-vivo${query}`, {
    signal,
  })
  return response.map(mapearSesionResumen)
}
